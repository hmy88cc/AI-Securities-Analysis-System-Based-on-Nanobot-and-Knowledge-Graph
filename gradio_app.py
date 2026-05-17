#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 量化助手（nanobot）— Gradio 网页界面

参考 qwen-agent/gui/web_ui.py：
  - agent_run 是 generator，每次 tool call / tool result 都 yield 刷新 chatbot
  - utils.py 用 <details> 折叠工具调用与结果

本实现：
  - respond() 是 generator，后台线程运行 nanobot，Hook 推事件到 Queue，主线程 yield
  - nanobot 的 message() 工具会走 bus 发送回复，这里用 bus consumer 兜底
  - 图片用 base64 内联

运行:
    python gradio_app.py
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import html as html_mod
import mimetypes
import os
import queue
import re
import sys
import threading
from pathlib import Path

if sys.platform == "win32":
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import gradio as gr

import agent as quant_agent
from nanobot.agent.hook import AgentHook, AgentHookContext

# ---------------------------------------------------------------------------
# 快捷提问（与 stock_analysis_assistant-6 保持一致）
# ---------------------------------------------------------------------------
PROMPT_SUGGESTIONS = [
    "查询贵州茅台最近一个月的股价走势",
    "查询2024年全年贵州茅台的收盘价走势",
    "对比2024年中芯国际和贵州茅台的涨跌幅",
    "获取贵州茅台最近新闻",
    "使用ARIMA模型预测贵州茅台未来7天的价格",
    "预测600519.SH股票未来5天的收盘价",
    "使用MACD分析贵州茅台过去一年的买卖点",
    "分析000858.SZ股票的MACD交易信号和收益率",
    "使用布林带检测600519.SH股票的超买超卖点",
    "分析000858.SZ股票的布林带信号和收益率",
    "使用Prophet分析600519.SH股票的趋势和周期性",
    "分析000858.SZ股票的年度和周度季节性模式",
]

SESSION_KEY = "quant:gradio"
_bot_singleton = None

# ---------------------------------------------------------------------------
# 对齐 qwen gui/utils.py 中的 <details> 折叠模板
# ---------------------------------------------------------------------------
TOOL_CALL_HTML = (
    '<details open>\n'
    '  <summary>调用工具 <b>{tool_name}</b> ...</summary>\n\n'
    '<pre style="white-space:pre-wrap;word-wrap:break-word;background:#f6f8fa;'
    'padding:8px;border-radius:4px;font-size:12px;max-height:200px;overflow:auto;">'
    '{tool_input}</pre>\n'
    '</details>\n'
)

TOOL_RESULT_HTML = (
    '<details>\n'
    '  <summary>工具返回结果</summary>\n\n'
    '<pre style="white-space:pre-wrap;word-wrap:break-word;background:#f0f4f0;'
    'padding:8px;border-radius:4px;font-size:12px;max-height:260px;overflow:auto;">'
    '{tool_output}</pre>\n'
    '</details>\n'
)

THINKING_INDICATOR = '\n\n<span style="color:gray;">思考中...</span>'


# ---------------------------------------------------------------------------
# Bot 单例
# ---------------------------------------------------------------------------
def get_bot():
    global _bot_singleton
    if _bot_singleton is None:
        _bot_singleton = quant_agent.build_bot()
    return _bot_singleton


# ---------------------------------------------------------------------------
# 图片 base64 内联
# ---------------------------------------------------------------------------
def _file_to_data_uri(path: Path) -> str | None:
    if not path.is_file():
        return None
    mime, _ = mimetypes.guess_type(str(path))
    if not mime or not mime.startswith("image/"):
        mime = "image/png"
    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _resolve_local_path(ref: str, workspace: Path) -> Path | None:
    ref = ref.strip()
    if ref.startswith(("http://", "https://", "data:")):
        return None
    p = (workspace / ref).resolve()
    if p.is_file():
        return p
    p2 = Path(ref).resolve()
    return p2 if p2.is_file() else None


def embed_local_images(markdown_text: str, workspace: Path) -> str:
    def repl(m: re.Match) -> str:
        alt_text, href = m.group(1), m.group(2).strip()
        local = _resolve_local_path(href, workspace)
        if not local:
            return m.group(0)
        uri = _file_to_data_uri(local)
        return f"![{alt_text}]({uri})" if uri else m.group(0)

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, markdown_text)


# ---------------------------------------------------------------------------
# Hook：推事件到 Queue
# ---------------------------------------------------------------------------
class GradioQuantHook(AgentHook):

    def __init__(self, event_q: queue.Queue) -> None:
        self._q = event_q

    async def before_execute_tools(self, ctx: AgentHookContext) -> None:
        for tc in ctx.tool_calls:
            args_str = str(tc.arguments)
            if len(args_str) > 600:
                args_str = args_str[:600] + "..."
            self._q.put({"type": "tool_call", "name": tc.name, "args": args_str})

    async def after_iteration(self, ctx: AgentHookContext) -> None:
        if ctx.tool_results:
            for r in ctx.tool_results:
                snippet = str(r)
                if len(snippet) > 1000:
                    snippet = snippet[:1000] + "..."
                self._q.put({"type": "tool_result", "content": snippet})


# ---------------------------------------------------------------------------
# Gradio messages 格式
# ---------------------------------------------------------------------------
def _msg(role: str, content: str) -> dict:
    return {"role": role, "content": content}


# ---------------------------------------------------------------------------
# Generator：逐步 yield 刷新对话（对齐 qwen web_ui.agent_run）
# ---------------------------------------------------------------------------
def respond(message: str, history: list):
    history = history or []
    text = (message or "").strip()
    if not text:
        yield history, ""
        return

    if not os.environ.get("DASHSCOPE_API_KEY", "").strip():
        yield history + [_msg("user", text), _msg("assistant", "未设置环境变量 DASHSCOPE_API_KEY")], ""
        return

    history = history + [_msg("user", text), _msg("assistant", '<span style="color:gray;">思考中...</span>')]
    yield history, ""

    event_q: queue.Queue = queue.Queue()

    def _run_bot():
        async def _async_run():
            bot = get_bot()
            bus = bot._loop.bus
            hook = GradioQuantHook(event_q)

            # 排空旧 bus 消息
            while True:
                try:
                    await asyncio.wait_for(bus.consume_outbound(), timeout=0.1)
                except (asyncio.TimeoutError, Exception):
                    break

            bus_finals: list[str] = []

            async def _consume_bus():
                while True:
                    try:
                        out = await asyncio.wait_for(bus.consume_outbound(), timeout=0.5)
                        if out and out.content:
                            meta = out.metadata or {}
                            if not meta.get("_progress"):
                                bus_finals.append(out.content)
                    except asyncio.TimeoutError:
                        continue
                    except asyncio.CancelledError:
                        break

            consumer = asyncio.create_task(_consume_bus())

            try:
                result = await bot.run(text, session_key=SESSION_KEY, hooks=[hook])
                content = result.content or ""

                await asyncio.sleep(0.3)
                consumer.cancel()
                try:
                    await consumer
                except asyncio.CancelledError:
                    pass

                # nanobot 的 message() 工具通过 bus 发回复，run() 返回空
                if not content.strip() and bus_finals:
                    content = "\n".join(bus_finals)

                event_q.put({"type": "done", "content": content})
            except Exception as e:
                consumer.cancel()
                try:
                    await consumer
                except (asyncio.CancelledError, Exception):
                    pass
                event_q.put({"type": "done", "content": "", "error": str(e)})

        asyncio.run(_async_run())

    thread = threading.Thread(target=_run_bot, daemon=True)
    thread.start()

    process_parts: list[str] = []

    while True:
        try:
            evt = event_q.get(timeout=0.3)
        except queue.Empty:
            continue

        evt_type = evt["type"]

        if evt_type == "tool_call":
            part = TOOL_CALL_HTML.format(
                tool_name=html_mod.escape(evt["name"]),
                tool_input=html_mod.escape(evt["args"]),
            )
            process_parts.append(part)
            history[-1] = _msg("assistant", "\n".join(process_parts) + THINKING_INDICATOR)
            yield history, ""

        elif evt_type == "tool_result":
            part = TOOL_RESULT_HTML.format(
                tool_output=html_mod.escape(evt["content"]),
            )
            process_parts.append(part)
            history[-1] = _msg("assistant", "\n".join(process_parts) + THINKING_INDICATOR)
            yield history, ""

        elif evt_type == "done":
            err = evt.get("error")
            raw_content = evt.get("content", "")

            if err:
                final_text = f"运行出错: {err}"
            else:
                final_text = embed_local_images(raw_content, quant_agent.WORKSPACE)

            # 只显示最终结果，不显示分析过程（process_parts）
            # 如果用户需要看过程，可以展开查看
            history[-1] = _msg("assistant", final_text)

            yield history, ""
            break

    thread.join(timeout=5)


# ---------------------------------------------------------------------------
# 界面
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="AI 量化助手 Gradio 界面")
    parser.add_argument("--server-name", type=str, default="127.0.0.1")
    parser.add_argument("--server-port", type=int, default=7860)
    parser.add_argument("--share", action="store_true")
    args = parser.parse_args()

    title = "AI 量化助手（nanobot + Gradio）"

    with gr.Blocks(title=title) as demo:
        gr.Markdown(f"# {title}")
        gr.Markdown(
            "基于 **nanobot** + 本地 stock_data.db：SQL 走势图、MACD、ARIMA、布林带、Prophet。"
            "\n\n图片以 base64 内联显示。"
            "\n\n**风险提示**：分析结果仅供参考，不构成投资建议。"
        )

        chatbot = gr.Chatbot(
            label="对话",
            type="messages",
            height=640,
            render_markdown=True,
            show_copy_button=True,
            sanitize_html=False,
        )
        msg = gr.Textbox(label="输入", placeholder="跟我聊聊吧～", lines=2)

        with gr.Row():
            submit = gr.Button("发送", variant="primary")
            clear = gr.Button("清空本页记录")

        gr.Examples(
            label="快捷提问（与原版 WebUI 建议一致）",
            examples=[[s] for s in PROMPT_SUGGESTIONS],
            inputs=msg,
        )

        submit.click(respond, inputs=[msg, chatbot], outputs=[chatbot, msg])
        msg.submit(respond, inputs=[msg, chatbot], outputs=[chatbot, msg])
        clear.click(lambda: ([], ""), outputs=[chatbot, msg])

    demo.queue().launch(
        server_name=args.server_name,
        server_port=args.server_port,
        share=args.share,
    )


if __name__ == "__main__":
    main()
