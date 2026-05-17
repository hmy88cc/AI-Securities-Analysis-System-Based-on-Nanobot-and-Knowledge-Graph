#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 量化助手 -- nanobot 版

基于 nanobot：AGENTS.md + skills 下脚本（exec）。能力与 stock_analysis_assistant-6 对齐：
  SQL 查询出图、MACD、ARIMA、布林带、Prophet；可选 web_search。

运行:
    python agent.py
    python agent.py -m "查询贵州茅台最近一个月的收盘价走势"

环境变量:
    DASHSCOPE_API_KEY  -- 通义千问
    TAVILY_API_KEY     -- Tavily 搜索（可选）
"""

import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

if sys.platform == "win32":
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

WORKSPACE = Path(__file__).resolve().parent
NANOBOT_ROOT = WORKSPACE.parent / "nanobot-main"
if str(NANOBOT_ROOT) not in sys.path:
    sys.path.insert(0, str(NANOBOT_ROOT))

from nanobot.agent.hook import AgentHook, AgentHookContext
from nanobot.agent.loop import AgentLoop
from nanobot.bus.queue import MessageBus
from nanobot.config.loader import load_config
from nanobot.nanobot import Nanobot, _make_provider


class QuantHook(AgentHook):
    """显示工具调用过程"""

    async def before_execute_tools(self, ctx: AgentHookContext) -> None:
        for tc in ctx.tool_calls:
            args_str = str(tc.arguments)[:120]
            print(f"  [{tc.name}] {args_str}")


def _inject_time_context() -> None:
    """将当前日期写入 memory/MEMORY.md"""
    memory_file = WORKSPACE / "memory" / "MEMORY.md"
    memory_file.parent.mkdir(parents=True, exist_ok=True)

    today_str = datetime.now().strftime("%Y年%m月%d日")
    weekday_names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    weekday_str = weekday_names[datetime.now().weekday()]

    memory_file.write_text(
        f"# 当前时间上下文\n\n"
        f"今天是 {today_str} {weekday_str}。\n"
        f"分析时注意：日线 `trade_date` 为已收盘数据；预测与回测结果仅供参考。\n",
        encoding="utf-8",
    )


def build_bot() -> Nanobot:
    dashscope_key = os.environ.get("DASHSCOPE_API_KEY", "")
    if not dashscope_key:
        print("[错误] 请设置环境变量 DASHSCOPE_API_KEY")
        sys.exit(1)

    config = load_config(WORKSPACE / "config.json")
    config.providers.dashscope.api_key = dashscope_key
    config.tools.web.search.api_key = os.environ.get("TAVILY_API_KEY", "")
    config.agents.defaults.workspace = str(WORKSPACE)

    provider = _make_provider(config)
    defaults = config.agents.defaults

    loop = AgentLoop(
        bus=MessageBus(),
        provider=provider,
        workspace=WORKSPACE,
        model=defaults.model,
        max_iterations=defaults.max_tool_iterations,
        context_window_tokens=defaults.context_window_tokens,
        max_tool_result_chars=defaults.max_tool_result_chars,
        web_config=config.tools.web,
        exec_config=config.tools.exec,
        restrict_to_workspace=False,
        timezone=defaults.timezone,
    )

    _inject_time_context()

    return Nanobot(loop)


async def run_interactive() -> None:
    bot = build_bot()
    loop = bot._loop

    skills = loop.context.skills.list_skills()
    skill_names = " | ".join(s["name"] for s in skills)
    print("=" * 60)
    print("  AI 量化助手 (nanobot 版)")
    print(f"  模型: {loop.model}")
    print(f"  技能: {skill_names}")
    print(f"  工作目录: {loop.workspace}")
    print("  请输入问题，quit 退出")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n你: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("助手: 再见。")
                break

            print("  [思考中...]")
            result = await bot.run(user_input, session_key="quant:interactive", hooks=[QuantHook()])
            print(f"\n助手: {result.content}")

        except KeyboardInterrupt:
            print("\n已退出")
            break
        except Exception as e:
            print(f"\n[错误] {type(e).__name__}: {e}")


async def run_single(message: str) -> None:
    bot = build_bot()
    print(f"问题: {message}")
    print("  [思考中...]")
    result = await bot.run(message, session_key="quant:oneshot", hooks=[QuantHook()])
    print(f"\n助手: {result.content}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="AI 量化助手 (nanobot)")
    parser.add_argument("-m", "--message", default=None, help="单次提问（不传则交互模式）")
    args = parser.parse_args()

    if args.message:
        asyncio.run(run_single(args.message))
    else:
        asyncio.run(run_interactive())


if __name__ == "__main__":
    main()
