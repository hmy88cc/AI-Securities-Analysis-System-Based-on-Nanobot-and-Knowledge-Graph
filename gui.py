#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专业金融分析界面 - nanobot 量化助手
基于 Gradio 的专业级金融软件风格界面

运行: python gui.py
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
import subprocess

import gradio as gr
import pandas as pd
import numpy as np

# 设置UTF-8编码
if sys.platform == "win32":
    os.environ.setdefault("PYTHONUTF8", "1")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WORKSPACE = Path(__file__).resolve().parent

# 添加lib目录到路径
sys.path.insert(0, str(WORKSPACE))

# 股票列表选项
STOCK_OPTIONS = [
    ("贵州茅台 (600519.SH)", "600519.SH"),
    ("五粮液 (000858.SZ)", "000858.SZ"),
    ("国泰君安 (601211.SH)", "601211.SH"),
    ("中芯国际 (688981.SH)", "688981.SH"),
]
STOCK_CODES = [code for _, code in STOCK_OPTIONS]

# ============================================================================
# 专业金融配色方案
# ============================================================================
class FinanceTheme:
    """专业金融主题配色"""
    # 主色调
    BG_PRIMARY = "#0a1628"      # 深蓝黑背景
    BG_SECONDARY = "#152238"    # 次级背景
    BG_CARD = "#1a2d4a"         # 卡片背景
    BORDER = "#2a4a6a"          # 边框颜色
    
    # 涨跌色
    GREEN = "#00c853"           # 上涨/盈利
    RED = "#ff1744"             # 下跌/亏损
    YELLOW = "#ffc107"          # 警告/中性
    BLUE = "#2196f3"            # 信息/链接
    
    # 文字色
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0b4c8"
    TEXT_MUTED = "#6b7c93"
    
    # 功能色
    ACCENT = "#00e5ff"          # 强调色
    SUCCESS = "#00c853"
    WARNING = "#ffc107"
    DANGER = "#ff1744"

# CSS样式 - 专业金融软件风格
CUSTOM_CSS = """
/* 蓝色到绿色渐变斜纹格子背景定义 */
.striped-bg {
    background-color: #e8f5e9;
    background-image: 
        /* 斜条纹 - 蓝色 */
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 20px,
            rgba(33, 150, 243, 0.15) 20px,
            rgba(33, 150, 243, 0.15) 40px
        ),
        /* 斜条纹 - 绿色 */
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 20px,
            rgba(76, 175, 80, 0.15) 20px,
            rgba(76, 175, 80, 0.15) 40px
        ),
        /* 主渐变 - 蓝色到绿色 */
        linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 50%, #bbdefb 100%);
}

/* 全局样式 */
.gradio-container {
    font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif !important;
}

.main {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 20px,
            rgba(33, 150, 243, 0.1) 20px,
            rgba(33, 150, 243, 0.1) 40px
        ),
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 20px,
            rgba(76, 175, 80, 0.1) 20px,
            rgba(76, 175, 80, 0.1) 40px
        ),
        linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 50%, #bbdefb 100%) !important;
    min-height: 100vh;
}

/* 标题栏 */
.header {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 10px,
            rgba(255, 255, 255, 0.1) 10px,
            rgba(255, 255, 255, 0.1) 20px
        ),
        linear-gradient(90deg, #1976d2 0%, #388e3c 100%);
    border-bottom: 2px solid #2e7d32;
    padding: 16px 24px;
}

.header h1 {
    color: #1565c0 !important;
    font-size: 24px !important;
    font-weight: 600 !important;
    margin: 0 !important;
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

.header .subtitle {
    color: #1565c0;
    font-size: 14px;
}

/* Tab样式 */
.tabs {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 10px,
            rgba(33, 150, 243, 0.08) 10px,
            rgba(33, 150, 243, 0.08) 20px
        ),
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 10px,
            rgba(76, 175, 80, 0.08) 10px,
            rgba(76, 175, 80, 0.08) 20px
        ),
        linear-gradient(135deg, #ffffff 0%, #f1f8e9 100%) !important;
    border-radius: 8px !important;
}

.tab-nav {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 10px,
            rgba(255, 255, 255, 0.3) 10px,
            rgba(255, 255, 255, 0.3) 20px
        ),
        linear-gradient(90deg, #1976d2 0%, #388e3c 100%) !important;
    border-radius: 8px 8px 0 0 !important;
    display: flex !important;
    flex-wrap: wrap !important;
}

.tab-nav button {
    color: #e8f5e9 !important;
    border: none !important;
    background: transparent !important;
    padding: 12px 20px !important;
    font-size: 14px !important;
    transition: all 0.3s !important;
    min-width: auto !important;
    flex: 1 !important;
    white-space: nowrap !important;
}

.tab-nav button:hover {
    color: #1565c0 !important;
    background: rgba(255, 255, 255, 0.4) !important;
}

.tab-nav button.selected {
    color: #1565c0 !important;
    border-bottom: 2px solid #1565c0 !important;
    background: rgba(255, 255, 255, 0.9) !important;
}

/* 强制显示Tab文字 */
.tab-nav button span,
.tab-nav button .svelte-1y8hoiu,
.tab-nav button * {
    opacity: 1 !important;
    visibility: visible !important;
    display: inline !important;
}

/* 确保Tab按钮内容可见 */
.tabitem {
    color: #212121 !important;
}

.tab-content {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 15px,
            rgba(33, 150, 243, 0.05) 15px,
            rgba(33, 150, 243, 0.05) 30px
        ),
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 15px,
            rgba(76, 175, 80, 0.05) 15px,
            rgba(76, 175, 80, 0.05) 30px
        ),
        linear-gradient(180deg, #f5f5f5 0%, #e8f5e9 100%) !important;
    border: 1px solid #81c784 !important;
    border-top: none !important;
    border-radius: 0 0 8px 8px !important;
    padding: 20px !important;
}

/* 卡片样式 */
.card {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 10px,
            rgba(33, 150, 243, 0.08) 10px,
            rgba(33, 150, 243, 0.08) 20px
        ),
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 10px,
            rgba(76, 175, 80, 0.08) 10px,
            rgba(76, 175, 80, 0.08) 20px
        ),
        linear-gradient(135deg, #ffffff 0%, #e8f5e9 100%) !important;
    border: 2px solid #81c784 !important;
    border-radius: 8px !important;
    padding: 16px !important;
    box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

.card-header {
    color: #1565c0 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    border-bottom: 1px solid #a5d6a7 !important;
    padding-bottom: 8px !important;
    margin-bottom: 12px !important;
}

/* 按钮样式 */
.btn-primary {
    background: linear-gradient(135deg, #1976d2 0%, #388e3c 100%) !important;
    color: #ffffff !important;
    border: none !important;
    padding: 10px 24px !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    transition: all 0.3s !important;
    box-shadow: 0 2px 8px rgba(25, 118, 210, 0.3);
}

.btn-primary:hover {
    box-shadow: 0 4px 20px rgba(56, 142, 60, 0.5) !important;
    transform: translateY(-2px) !important;
}

.btn-secondary {
    background: #81c784 !important;
    color: #1565c0 !important;
    border: 1px solid #66bb6a !important;
    padding: 10px 24px !important;
    border-radius: 6px !important;
}

.btn-secondary:hover {
    background: #a5d6a7 !important;
}

/* 输入框样式 */
.input-box {
    background: #ffffff !important;
    border: 1px solid #81c784 !important;
    border-radius: 6px !important;
    color: #212121 !important;
    padding: 12px !important;
}

.input-box:focus {
    border-color: #1976d2 !important;
    box-shadow: 0 0 0 2px rgba(25, 118, 210, 0.2) !important;
}

/* 数据表格 */
.data-table {
    background: #ffffff !important;
    border: 1px solid #81c784 !important;
    border-radius: 6px !important;
}

.data-table th {
    background: linear-gradient(135deg, #1976d2 0%, #388e3c 100%) !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    padding: 12px !important;
}

.data-table td {
    color: #212121 !important;
    padding: 10px 12px !important;
    border-bottom: 1px solid #c8e6c9 !important;
}

.data-table tr:hover {
    background: rgba(56, 142, 60, 0.1) !important;
}

/* 涨跌颜色 */
.price-up {
    color: #2e7d32 !important;
    font-weight: 600 !important;
}

.price-down {
    color: #c62828 !important;
    font-weight: 600 !important;
}

.price-neutral {
    color: #616161 !important;
}

/* 指标卡片 - 蓝色到绿色渐变斜纹格子背景 */
.metric-card {
    background: 
        repeating-linear-gradient(
            45deg,
            transparent,
            transparent 8px,
            rgba(33, 150, 243, 0.15) 8px,
            rgba(33, 150, 243, 0.15) 16px
        ),
        repeating-linear-gradient(
            -45deg,
            transparent,
            transparent 8px,
            rgba(76, 175, 80, 0.15) 8px,
            rgba(76, 175, 80, 0.15) 16px
        ),
        linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 50%, #c8e6c9 100%) !important;
    border: 3px solid #66bb6a !important;
    border-radius: 10px !important;
    padding: 20px !important;
    text-align: center !important;
    color: #212121 !important;
    box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3), inset 0 1px 0 rgba(255,255,255,0.5) !important;
    min-width: 120px;
}

.metric-label {
    color: #1565c0 !important;
    font-size: 13px !important;
    margin-bottom: 10px;
    font-weight: 600;
}

.metric-value {
    color: #1b5e20 !important;
    font-size: 26px !important;
    font-weight: 700 !important;
}

.metric-change {
    font-size: 14px;
    margin-top: 6px;
}

/* 状态指示器 */
.status-online {
    color: #2e7d32;
    display: flex;
    align-items: center;
    gap: 6px;
}

.status-online::before {
    content: '';
    width: 8px;
    height: 8px;
    background: #4caf50;
    border-radius: 50%;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

/* 图表容器 */
.chart-container {
    background: #ffffff;
    border: 1px solid #81c784;
    border-radius: 8px;
    padding: 16px;
}

/* 进度条 */
.progress-bar {
    height: 6px;
    background: #c8e6c9;
    border-radius: 3px;
    overflow: hidden;
}

.progress-fill {
    height: 100%;
    border-radius: 3px;
    transition: width 0.5s ease;
}

.progress-green {
    background: linear-gradient(90deg, #4caf50, #81c784);
}

.progress-red {
    background: linear-gradient(90deg, #f44336, #e57373);
}

/* 标签 */
.tag {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 600;
}

.tag-green {
    background: rgba(76, 175, 80, 0.2);
    color: #2e7d32;
    border: 1px solid #4caf50;
}

.tag-red {
    background: rgba(244, 67, 54, 0.2);
    color: #c62828;
    border: 1px solid #f44336;
}

.tag-blue {
    background: rgba(33, 150, 243, 0.2);
    color: #1565c0;
    border: 1px solid #2196f3;
}

.tag-yellow {
    background: rgba(255, 193, 7, 0.2);
    color: #f57f17;
    border: 1px solid #ffc107;
}

/* 脚注 */
.footer {
    text-align: center;
    padding: 20px;
    color: #616161;
    font-size: 12px;
    border-top: 1px solid #81c784;
    background: linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 100%);
}

/* 响应式 */
@media (max-width: 768px) {
    .metric-card {
        margin-bottom: 12px;
    }
}

/* Gradio 5.x Tab修复 - 强制显示所有Tab文字 */
.tabs-nav {
    display: flex !important;
    flex-wrap: wrap !important;
}

.tabs-nav button {
    opacity: 1 !important;
    min-width: 120px !important;
    justify-content: center !important;
}

/* 强制显示Tab文字，不管是否选中 */
.tabs-nav button > * {
    display: inline !important;
    opacity: 1 !important;
}

/* 确保Tab按钮高度足够显示文字 */
.tabs-nav button {
    height: auto !important;
    min-height: 44px !important;
    padding: 8px 16px !important;
}

/* 修复移动端Tab显示 */
.tabs-container {
    min-width: 100% !important;
}

/* Gradio 5 新版Tab选择器 */
[role="tablist"] {
    display: flex !important;
    flex-wrap: wrap !important;
}

[role="tablist"] button {
    opacity: 1 !important;
    color: #e8f5e9 !important;
}

[role="tablist"] button[aria-selected="true"] {
    color: #1565c0 !important;
    border-bottom: 2px solid #1565c0 !important;
}

/* 隐藏的文字恢复显示 */
[role="tablist"] button span {
    display: inline !important;
    opacity: 1 !important;
}

/* 强制Tab文字显示 */
.gr-tab-nav button span {
    display: inline-block !important;
    visibility: visible !important;
    opacity: 1 !important;
    max-width: none !important;
    overflow: visible !important;
}

/* 强制所有 Tab 内容同时展开 */
.tabitem {
    display: block !important;
}

/* 确保所有 Tab 都可见 */
.gr-tabitem {
    display: block !important;
    visibility: visible !important;
}

/* 隐藏 Tab 切换器，只显示内容 */
.tabs-nav {
    display: flex !important;
}

.tabs-nav button {
    opacity: 1 !important;
}

.tabs-nav button:not([aria-selected="true"]) {
    opacity: 0.7 !important;
}
"""

# ============================================================================
# 数据和工具函数
# ============================================================================

def get_stock_data(ts_code: str, days: int = 30) -> pd.DataFrame:
    """获取股票数据"""
    try:
        import sqlite3
        db_path = WORKSPACE / "stock_data.db"
        if not db_path.exists():
            return pd.DataFrame()
        
        conn = sqlite3.connect(str(db_path))
        query = f"""
            SELECT trade_date, open, high, low, close, vol, amount, change, pct_chg
            FROM stock_history
            WHERE ts_code = '{ts_code}'
            ORDER BY trade_date DESC
            LIMIT {days}
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        return pd.DataFrame()

def get_stock_info(ts_code: str) -> dict:
    """获取股票基本信息"""
    try:
        import sqlite3
        db_path = WORKSPACE / "stock_data.db"
        if not db_path.exists():
            return {}
        
        conn = sqlite3.connect(str(db_path))
        query = f"SELECT * FROM stock_history WHERE ts_code = '{ts_code}' LIMIT 1"
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        if not df.empty:
            return {
                "name": df.iloc[0].get("stock_name", ts_code),
                "code": ts_code,
                "close": df.iloc[0]["close"],
                "change": df.iloc[0]["change"],
                "pct_chg": df.iloc[0]["pct_chg"]
            }
        return {}
    except:
        return {}

def run_skill_script(script_path: str, args: dict) -> dict:
    """运行技能脚本"""
    cmd = ["python", str(script_path)]
    for k, v in args.items():
        if v is not None:
            cmd.extend([f"--{k}", str(v)])
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(WORKSPACE)
        )
        if result.stdout:
            for line in result.stdout.strip().split('\n'):
                if line.startswith('{') or line.startswith('['):
                    try:
                        return json.loads(line)
                    except:
                        pass
        return {}
    except Exception as e:
        return {"error": str(e)}

# ============================================================================
# 界面组件
# ============================================================================

def create_header():
    """创建标题栏"""
    with gr.Group():
        gr.HTML("""
        <div class="header">
            <h1>📈 nanobot 智能量化分析平台</h1>
            <div class="subtitle">
                <span class="status-online">系统运行中</span>
                <span style="margin-left: 20px;">📅 """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</span>
            </div>
        </div>
        """)
    return None

def create_metric_card(label: str, value: str, change: str = None, is_positive: bool = None):
    """创建指标卡片"""
    change_class = ""
    if change:
        if is_positive:
            change_class = "price-up"
            change = f"▲ {change}"
        elif is_positive is False:
            change_class = "price-down"
            change = f"▼ {change}"
        else:
            change_class = "price-neutral"
            change = f"■ {change}"
    
    return gr.HTML(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {f'<div class="metric-change {change_class}">{change}</div>' if change else ''}
    </div>
    """)

def format_price(price: float) -> str:
    """格式化价格"""
    return f"¥{price:,.2f}"

def format_percent(pct: float) -> str:
    """格式化百分比"""
    sign = "+" if pct >= 0 else ""
    return f"{sign}{pct:.2f}%"

# ============================================================================
# Tab 1: 行情查询
# ============================================================================

def tab_quotation():
    with gr.TabItem("📊 行情查询"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">股票查询</div>')
                ts_code_input = gr.Textbox(
                    label="股票代码",
                    placeholder="如: 600519.SH",
                    value="600519.SH"
                )
                days_input = gr.Slider(
                    minimum=5,
                    maximum=365,
                    value=30,
                    step=5,
                    label="查询天数"
                )
                stock_compare = gr.Textbox(
                    label="对比股票（可选）",
                    placeholder="如: 000858.SZ,601211.SH",
                    lines=2
                )
                query_btn = gr.Button("查询", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                stock_info_display = gr.HTML("")
                chart_display = gr.HTML("")
        
        with gr.Row():
            with gr.Column():
                gr.HTML('<div class="card-header">历史行情</div>')
                data_table = gr.DataFrame()
        
        query_btn.click(
            fn=query_stock,
            inputs=[ts_code_input, days_input, stock_compare],
            outputs=[stock_info_display, chart_display, data_table]
        )
        
        return {
            "ts_code_input": ts_code_input,
            "days_input": days_input,
            "query_btn": query_btn
        }

def query_stock(ts_code: str, days: int, compare: str = None):
    """查询股票行情"""
    # 获取基本信息
    info = get_stock_info(ts_code)
    
    if not info:
        return (
            '<div class="card"><p style="color: #ff1744;">未找到股票数据，请检查股票代码</p></div>',
            "",
            pd.DataFrame()
        )
    
    # 涨跌颜色
    is_up = info.get("pct_chg", 0) >= 0
    color = FinanceTheme.GREEN if is_up else FinanceTheme.RED
    arrow = "▲" if is_up else "▼"
    
    # 生成指标卡片HTML
    info_html = f"""
    <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="metric-card">
            <div class="metric-label">股票名称</div>
            <div class="metric-value" style="color: #00e5ff;">{info.get('name', ts_code)}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">股票代码</div>
            <div class="metric-value">{ts_code}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">最新价</div>
            <div class="metric-value">{format_price(info.get('close', 0))}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">涨跌额</div>
            <div class="metric-value" style="color: {color};">{arrow} {abs(info.get('change', 0)):.2f}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">涨跌幅</div>
            <div class="metric-value" style="color: {color};">{arrow} {abs(info.get('pct_chg', 0)):.2f}%</div>
        </div>
    </div>
    """
    
    # 获取数据并显示
    df = get_stock_data(ts_code, days)
    
    return info_html, "", df

# ============================================================================
# Tab 2: 技术分析
# ============================================================================

def tab_technical():
    with gr.TabItem("🔬 技术分析"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">分析参数</div>')
                tech_ts_code = gr.Textbox(
                    label="股票代码",
                    placeholder="如: 600519.SH",
                    value="600519.SH"
                )
                analysis_type = gr.Dropdown(
                    label="分析类型",
                    choices=["MACD", "RSI", "布林带", "全部"],
                    value="全部"
                )
                analyze_btn = gr.Button("开始分析", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                analysis_result = gr.HTML("")
        
        with gr.Row():
            analysis_chart = gr.Image()
        
        analyze_btn.click(
            fn=run_technical_analysis,
            inputs=[tech_ts_code, analysis_type],
            outputs=[analysis_result, analysis_chart]
        )
        
        return {"analyze_btn": analyze_btn}

def run_technical_analysis(ts_code: str, analysis_type: str):
    """运行技术分析"""
    scripts = {
        "MACD": WORKSPACE / "skills" / "macd-analysis" / "scripts" / "run_macd.py",
        "RSI": WORKSPACE / "skills" / "rsi-analysis" / "scripts" / "run_rsi.py",
        "布林带": WORKSPACE / "skills" / "bollinger" / "scripts" / "run_bollinger.py"
    }

    # 获取图表路径
    chart_path = None

    if analysis_type == "全部":
        # 运行所有分析
        for name, script in scripts.items():
            result = run_skill_script(script, {"ts-code": ts_code})
            if result and result.get("ok"):
                chart_str = result.get("chart", "")
                if chart_str:
                    chart_path = chart_str.strip()
                    break
    else:
        script = scripts.get(analysis_type)
        if script and script.exists():
            result = run_skill_script(script, {"ts-code": ts_code})
            if result and result.get("ok"):
                chart_str = result.get("chart", "")
                if chart_str:
                    chart_path = chart_str.strip()

    return "", chart_path

# ============================================================================
# Tab 3: 风控指标
# ============================================================================

def tab_risk():
    with gr.TabItem("🛡️ 风控指标"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">风控参数</div>')
                risk_ts_code = gr.Textbox(
                    label="股票代码",
                    placeholder="如: 600519.SH",
                    value="600519.SH"
                )
                initial_amount = gr.Number(
                    label="初始资金（元）",
                    value=100000
                )
                calc_risk_btn = gr.Button("计算风控指标", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                risk_result = gr.HTML("")
        
        with gr.Row():
            risk_chart = gr.Image()
        
        calc_risk_btn.click(
            fn=run_risk_analysis,
            inputs=[risk_ts_code, initial_amount],
            outputs=[risk_result, risk_chart]
        )
        
        return {"calc_risk_btn": calc_risk_btn}

def run_risk_analysis(ts_code: str, initial_amount: float):
    """运行风控分析"""
    script = WORKSPACE / "skills" / "risk-indicators" / "scripts" / "run_risk.py"
    result = run_skill_script(script, {"ts-code": ts_code, "initial-amount": initial_amount})
    
    if result and result.get("ok"):
        mdd = result.get("max_drawdown", {})
        vol = result.get("annualized_volatility", {})
        pnl = result.get("portfolio_simulation", {})
        var = result.get("var", {})
        vol_anomaly = result.get("volatility_anomaly", {})
        
        # 评估风险等级
        mdd_value = mdd.get("value", 0)
        if mdd_value < 10:
            risk_level = "低风险"
            risk_tag = "tag-green"
        elif mdd_value < 20:
            risk_level = "中等风险"
            risk_tag = "tag-yellow"
        else:
            risk_level = "高风险"
            risk_tag = "tag-red"
        
        result_html = f"""
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px;">
            <div class="card">
                <div class="card-header">📉 最大回撤</div>
                <div style="text-align: center;">
                    <div style="font-size: 36px; font-weight: 700; color: {'#ff1744' if mdd_value > 15 else '#ffc107' if mdd_value > 10 else '#00c853'};">
                        -{mdd_value:.2f}%
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px; margin-top: 8px;">
                        从 {mdd.get('description', '').split('跌至')[0] if '跌至' in mdd.get('description', '') else '高点'} 跌至最低点
                    </p>
                    <span class="tag {risk_tag}">{risk_level}</span>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">📊 年化波动率</div>
                <div style="text-align: center;">
                    <div style="font-size: 36px; font-weight: 700; color: #2196f3;">
                        {vol.get('annualized_volatility', 0):.2f}%
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px; margin-top: 8px;">
                        日波动率: {vol.get('daily_volatility', 0):.4f}
                    </p>
                    <span class="tag tag-blue">波动等级: {'高' if vol.get('annualized_volatility', 0) > 25 else '中' if vol.get('annualized_volatility', 0) > 15 else '低'}</span>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">💰 持仓盈亏模拟</div>
                <div style="text-align: center;">
                    <div style="font-size: 24px; font-weight: 700; color: {'#00c853' if pnl.get('profit_loss', 0) >= 0 else '#ff1744'};">
                        {pnl.get('profit_loss', 0):,.2f} 元
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px; margin-top: 8px;">
                        盈亏率: <span class="{'price-up' if pnl.get('profit_loss_pct', 0) >= 0 else 'price-down'}">{pnl.get('profit_loss_pct', 0):.2f}%</span>
                    </p>
                    <p style="color: #a0b4c8; font-size: 12px;">
                        当前市值: ¥{pnl.get('current_value', 0):,.2f}
                    </p>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">⚠️ VaR风险价值</div>
                <div style="text-align: center;">
                    <div style="font-size: 36px; font-weight: 700; color: #ffc107;">
                        ¥{var.get('var', 0):,.2f}
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px; margin-top: 8px;">
                        95%置信度下最大单日损失
                    </p>
                    <span class="tag {'tag-red' if var.get('var', 0) > 5000 else 'tag-yellow' if var.get('var', 0) > 3000 else 'tag-green'}">
                        风险敞口: ¥{var.get('var', 0):,.2f}
                    </span>
                </div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 16px;">
            <div class="card-header">🔔 波动率异常检测</div>
            <div style="display: flex; align-items: center; gap: 20px;">
                <span class="tag {'tag-red' if vol_anomaly.get('is_anomaly') else 'tag-green'}">
                    {'⚠️ 波动异常' if vol_anomaly.get('is_anomaly') else '✓ 正常'}
                </span>
                <div>
                    <p style="color: #a0b4c8; font-size: 12px;">近期波动率: {vol_anomaly.get('short_volatility', 0):.2f}%</p>
                    <p style="color: #a0b4c8; font-size: 12px;">长期波动率: {vol_anomaly.get('long_volatility', 0):.2f}%</p>
                    <p style="color: #a0b4c8; font-size: 12px;">比值: {vol_anomaly.get('ratio', 0):.2f}</p>
                </div>
            </div>
        </div>
        
        <div style="margin-top: 16px; padding: 12px; background: rgba(255, 23, 68, 0.1); border: 1px solid #ff1744; border-radius: 6px;">
            <p style="color: #ff1744; font-size: 12px; margin: 0;">
                ⚠️ <strong>风险提示</strong>: {result.get('risk_disclaimer', '本分析基于历史数据，不构成投资建议。')}
            </p>
        </div>
        """
        
        # 获取图表路径
        chart_path = result.get("chart", "")
        if not chart_path:
            chart_path = None
        
        return result_html, chart_path
    
    return "<div class='card'><p style='color: #ff1744;'>风控分析失败</p></div>", None

# ============================================================================
# Tab 4: 智能选股
# ============================================================================

def tab_stock_pick():
    with gr.TabItem("🎯 智能选股"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">选股策略</div>')
                strategy_type = gr.Dropdown(
                    label="选股策略",
                    choices=["趋势类", "价值类", "超短线", "全部"],
                    value="全部"
                )
                min_score = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=10,
                    step=5,
                    label="最低评分"
                )
                pick_btn = gr.Button("开始选股", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                pick_result = gr.HTML("")
        
        with gr.Row():
            pick_chart = gr.Image()
        
        with gr.Row():
            pick_table = gr.DataFrame()
        
        pick_btn.click(
            fn=run_stock_pick,
            inputs=[strategy_type, min_score],
            outputs=[pick_result, pick_chart, pick_table]
        )
        
        return {"pick_btn": pick_btn}

def run_stock_pick(strategy: str, min_score: float):
    """运行智能选股"""
    script = WORKSPACE / "skills" / "smart-pick" / "scripts" / "run_pick.py"
    result = run_skill_script(script, {"strategy": strategy})
    
    if result and result.get("ok"):
        tables = result.get("tables", [])
        charts = result.get("charts", [])
        
        # 获取图表路径
        chart_path = None
        if charts:
            chart_str = charts[0]
            if "(" in chart_str:
                chart_path = chart_str.split("(")[1].replace(")", "").strip()
        
        # 获取表格数据
        df = pd.DataFrame()
        if tables and len(tables) > 1:
            try:
                # 尝试解析表格
                import re
                table_str = tables[1]
                lines = table_str.strip().split('\n')
                if len(lines) > 2:
                    headers = [h.strip() for h in lines[0].split('|')[1:-1]]
                    data = []
                    for line in lines[2:]:
                        cells = [c.strip() for c in line.split('|')[1:-1]]
                        if len(cells) == len(headers):
                            data.append(cells)
                    df = pd.DataFrame(data, columns=headers)
            except:
                pass
        
        summary_html = f"""
        <div class="card">
            <div class="card-header">选股结果摘要</div>
            <div style="display: flex; gap: 20px; flex-wrap: wrap;">
        """
        for summary in result.get("summary", []):
            summary_html += f'<span style="color: #a0b4c8;">• {summary}</span>'
        summary_html += f"""
            </div>
            <div style="margin-top: 12px;">
                <span class="tag tag-green">{result.get('disclaimer', '选股结果仅供参考')}</span>
            </div>
        </div>
        """
        
        return summary_html, chart_path, df
    
    return "<div class='card'><p style='color: #ff1744;'>选股失败</p></div>", None, pd.DataFrame()

# ============================================================================
# Tab 5: 预测分析
# ============================================================================

def tab_prediction():
    with gr.TabItem("🔮 预测分析"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">预测参数</div>')
                pred_ts_code = gr.Textbox(
                    label="股票代码",
                    placeholder="如: 600519.SH",
                    value="600519.SH"
                )
                forecast_days = gr.Slider(
                    minimum=3,
                    maximum=30,
                    value=7,
                    step=1,
                    label="预测天数"
                )
                model_type = gr.Dropdown(
                    label="预测模型",
                    choices=["ARIMA", "Prophet", "全部"],
                    value="ARIMA"
                )
                predict_btn = gr.Button("开始预测", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                pred_result = gr.HTML("")
        
        with gr.Row():
            pred_chart = gr.Image()
        
        predict_btn.click(
            fn=run_prediction,
            inputs=[pred_ts_code, forecast_days, model_type],
            outputs=[pred_result, pred_chart]
        )
        
        return {"predict_btn": predict_btn}

def run_prediction(ts_code: str, days: int, model: str):
    """运行预测分析"""
    scripts = {
        "ARIMA": WORKSPACE / "skills" / "arima-predict" / "scripts" / "run_arima.py",
        "Prophet": WORKSPACE / "skills" / "prophet-cycle" / "scripts" / "run_prophet.py"
    }
    
    results = {}
    if model == "全部":
        for name, script in scripts.items():
            result = run_skill_script(script, {"ts-code": ts_code, "days": days})
            results[name] = result
    else:
        script = scripts.get(model)
        if script and script.exists():
            result = run_skill_script(script, {"ts-code": ts_code, "days": days})
            results[model] = result
    
    # 获取图表
    chart_path = None
    for name, result in results.items():
        if result:
            chart = result.get("chart", "") or result.get("trend_chart", "")
            # 直接使用chart路径（已经是绝对路径）
            if chart:
                chart_path = chart.strip()
                break
    
    # 生成预测结果HTML
    summary_html = "<div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px;'>"
    for name, result in results.items():
        if result and result.get("ok"):
            if name == "ARIMA":
                predictions = result.get("predictions", [])
                last_price = result.get("last_price", 0)
                next_price = predictions[0] if predictions else last_price
                change = ((next_price - last_price) / last_price * 100) if last_price else 0
                
                summary_html += f"""
                <div class="card">
                    <div class="card-header">📈 ARIMA 预测</div>
                    <p><strong>当前价格:</strong> ¥{last_price:.2f}</p>
                    <p><strong>预测价格:</strong> <span class="{'price-up' if change >= 0 else 'price-down'}">¥{next_price:.2f} ({change:+.2f}%)</span></p>
                    <p><strong>预测天数:</strong> {days} 天</p>
                    <p><strong>置信区间:</strong> 95%</p>
                </div>
                """
            elif name == "Prophet":
                summary_html += f"""
                <div class="card">
                    <div class="card-header">📊 Prophet 周期分析</div>
                    <p><strong>趋势:</strong> {result.get('trend', '未知')}</p>
                    <p><strong>周效应:</strong> {result.get('weekly_effect', '未知')}</p>
                    <p><strong>年效应:</strong> {result.get('yearly_effect', '未知')}</p>
                </div>
                """
    summary_html += "</div>"
    
    summary_html += """
    <div style="margin-top: 16px; padding: 12px; background: rgba(255, 193, 7, 0.1); border: 1px solid #ffc107; border-radius: 6px;">
        <p style="color: #ffc107; font-size: 12px; margin: 0;">
            ⚠️ <strong>预测提示</strong>: 预测基于历史数据，未纳入政策、突发事件等因素，仅供参考。
        </p>
    </div>
    """
    
    return summary_html, chart_path

# ============================================================================
# Tab 6: ATR止损
# ============================================================================

def tab_atr():
    with gr.TabItem("🎚️ ATR止损"):
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML('<div class="card-header">止损参数</div>')
                atr_ts_code = gr.Textbox(
                    label="股票代码",
                    placeholder="如: 600519.SH",
                    value="600519.SH"
                )
                atr_multiplier = gr.Slider(
                    minimum=1.5,
                    maximum=4.0,
                    value=2.5,
                    step=0.1,
                    label="ATR倍数"
                )
                account_value = gr.Number(
                    label="账户金额（元）",
                    value=100000
                )
                risk_percent = gr.Slider(
                    minimum=0.5,
                    maximum=5.0,
                    value=2.0,
                    step=0.1,
                    label="单笔风险比例（%）"
                )
                atr_btn = gr.Button("计算止损位", variant="primary", size="sm")
            
            with gr.Column(scale=2):
                atr_result = gr.HTML("")
        
        with gr.Row():
            atr_chart = gr.Image()
        
        atr_btn.click(
            fn=run_atr_analysis,
            inputs=[atr_ts_code, atr_multiplier, account_value, risk_percent],
            outputs=[atr_result, atr_chart]
        )
        
        return {"atr_btn": atr_btn}

def run_atr_analysis(ts_code: str, atr_mult: float, account: float, risk_pct: float):
    """运行ATR止损分析"""
    script = WORKSPACE / "skills" / "atr-stop-loss" / "scripts" / "run_atr.py"
    result = run_skill_script(script, {
        "ts-code": ts_code,
        "atr-multiplier": atr_mult,
        "account-value": account,
        "risk-percent": risk_pct
    })
    
    if result and result.get("ok"):
        atr = result.get("atr", {})
        stop = result.get("stop_levels", {})
        position = result.get("position_management", {})
        
        # 风险评估
        risk_reward = stop.get("risk_reward_ratio", 0)
        if risk_reward >= 2:
            assessment = "优秀"
            assessment_tag = "tag-green"
        elif risk_reward >= 1.5:
            assessment = "良好"
            assessment_tag = "tag-blue"
        else:
            assessment = "一般"
            assessment_tag = "tag-yellow"
        
        result_html = f"""
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 16px;">
            <div class="card">
                <div class="card-header">📊 ATR指标</div>
                <div style="text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #2196f3;">
                        {atr.get('value', 0):.2f}
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px;">{atr.get('period', 20)}日平均真实波幅</p>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">🔴 止损位</div>
                <div style="text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #ff1744;">
                        ¥{stop.get('stop_loss_price', 0):.2f}
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px;">
                        距当前: <span class="price-down">{stop.get('distance_to_stop_pct', 0):.2f}%</span>
                    </p>
                    <span class="tag tag-red">损失: ¥{stop.get('distance_to_stop', 0):.2f}</span>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">🟢 止盈位</div>
                <div style="text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #00c853;">
                        ¥{stop.get('take_profit_price', 0):.2f}
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px;">
                        距当前: <span class="price-up">{stop.get('take_profit_pct', 0):.2f}%</span>
                    </p>
                </div>
            </div>
            
            <div class="card">
                <div class="card-header">📈 风险收益比</div>
                <div style="text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #ffc107;">
                        1:{risk_reward:.1f}
                    </div>
                    <p style="color: #a0b4c8; font-size: 12px;">止损1元 vs 盈利{risk_reward:.1f}元</p>
                    <span class="tag {assessment_tag}">{assessment}</span>
                </div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 16px;">
            <div class="card-header">💼 仓位管理建议</div>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px;">
                <div>
                    <p style="color: #a0b4c8; font-size: 12px;">建议买入股数</p>
                    <p style="font-size: 24px; font-weight: 700; color: #00e5ff;">{position.get('shares_to_buy', 0)} 股</p>
                </div>
                <div>
                    <p style="color: #a0b4c8; font-size: 12px;">仓位市值</p>
                    <p style="font-size: 24px; font-weight: 700;">¥{position.get('position_value', 0):,.2f}</p>
                </div>
                <div>
                    <p style="color: #a0b4c8; font-size: 12px;">仓位占比</p>
                    <p style="font-size: 24px; font-weight: 700;">{position.get('position_pct', 0):.1f}%</p>
                </div>
                <div>
                    <p style="color: #a0b4c8; font-size: 12px;">最大风险金额</p>
                    <p style="font-size: 24px; font-weight: 700; color: #ff1744;">¥{position.get('max_risk_amount', 0):,.2f}</p>
                </div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 16px;">
            <div class="card-header">📋 操作建议</div>
            <ul style="color: #a0b4c8; font-size: 14px;">
        """
        for suggestion in result.get("suggestions", []):
            result_html += f"<li>{suggestion}</li>"
        result_html += f"""
            </ul>
        </div>
        
        <div style="margin-top: 16px; padding: 12px; background: rgba(255, 193, 7, 0.1); border: 1px solid #ffc107; border-radius: 6px;">
            <p style="color: #ffc107; font-size: 12px; margin: 0;">
                ⚠️ {result.get('disclaimer', 'ATR止损策略仅供参考，实际交易需结合市场环境。')}
            </p>
        </div>
        """
        
        # 获取图表
        chart_path = result.get("chart", "")
        if not chart_path:
            chart_path = None
        
        return result_html, chart_path
    
    return "<div class='card'><p style='color: #ff1744;'>ATR分析失败</p></div>", None

# ============================================================================
# Tab 7: AI助手
# ============================================================================

def tab_ai_assistant():
    with gr.TabItem("🤖 AI助手"):
        gr.HTML("""
        <div class="card" style="text-align: center; padding: 40px;">
            <h2 style="color: #00e5ff; margin-bottom: 16px;">nanobot 智能量化助手</h2>
            <p style="color: #a0b4c8; margin-bottom: 24px;">
                基于通义千问大模型，理解您的量化分析需求，自动调用各种分析工具
            </p>
            <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; margin-bottom: 24px;">
                <span class="tag tag-blue">SQL查询</span>
                <span class="tag tag-blue">技术分析</span>
                <span class="tag tag-blue">风控指标</span>
                <span class="tag tag-blue">智能选股</span>
                <span class="tag tag-blue">价格预测</span>
                <span class="tag tag-blue">新闻分析</span>
            </div>
            <p style="color: #6b7c93; font-size: 12px;">
                提示：您可以用自然语言描述您的分析需求，如：<br>
                "分析贵州茅台最近一个月的走势和MACD指标"<br>
                "帮我找出最近符合条件的趋势股"<br>
                "预测五粮液未来一周的价格走势"
            </p>
        </div>
        """)
        
        chat_input = gr.Textbox(
            label="输入您的分析需求",
            placeholder="如：分析贵州茅台最近一个月的走势和MACD指标",
            lines=3
        )
        chat_btn = gr.Button("发送", variant="primary", size="sm")
        chat_output = gr.HTML("")
        
        return {"chat_input": chat_input, "chat_btn": chat_btn}

# ============================================================================
# 主界面
# ============================================================================

def create_ui():
    """创建主界面"""
    with gr.Blocks(css=CUSTOM_CSS, title="nanobot 智能量化分析平台") as app:
        # 标题
        gr.HTML("""
        <div style="
            background: 
                repeating-linear-gradient(
                    45deg,
                    transparent,
                    transparent 15px,
                    rgba(255, 255, 255, 0.3) 15px,
                    rgba(255, 255, 255, 0.3) 30px
                ),
                linear-gradient(135deg, #1976d2 0%, #388e3c 100%);
            padding: 30px 20px;
            text-align: center;
            border-bottom: 3px solid #4caf50;
            box-shadow: 0 4px 20px rgba(56, 142, 60, 0.3);
        ">
            <h1 style="
                font-size: 36px !important;
                font-weight: 800 !important;
                background: linear-gradient(90deg, #ffffff, #e8f5e9, #ffffff);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin: 0 0 12px 0 !important;
                text-shadow: none;
                letter-spacing: 2px;
            ">
                基于 nanobot 的股票智能量化分析系统
            </h1>
            <div style="color: #e8f5e9; font-size: 15px; font-weight: 500;">
                📅 """ + datetime.now().strftime("%Y-%m-%d %H:%M") + """
            </div>
        </div>
        """)

        # 使用 Tabs 结构，所有 Tab 默认展开
        with gr.Tabs():
            # Tab 1: 行情查询
            with gr.TabItem("📊 行情查询"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">股票查询</div>')
                        ts_code_input = gr.Dropdown(
                            label="股票代码",
                            choices=STOCK_OPTIONS,
                            value="600519.SH"
                        )
                        days_input = gr.Slider(
                            minimum=5,
                            maximum=365,
                            value=30,
                            step=5,
                            label="查询天数"
                        )
                        stock_compare = gr.Textbox(
                            label="对比股票（可选）",
                            placeholder="如: 000858.SZ,601211.SH",
                            lines=2
                        )
                        query_btn = gr.Button("查询", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        stock_info_display = gr.HTML("")
                        chart_display = gr.HTML("")

                with gr.Row():
                    with gr.Column():
                        gr.HTML('<div class="card-header">历史行情</div>')
                        data_table = gr.DataFrame()

                query_btn.click(
                    fn=query_stock,
                    inputs=[ts_code_input, days_input, stock_compare],
                    outputs=[stock_info_display, chart_display, data_table]
                )

            # Tab 2: 技术分析
            with gr.TabItem("🔬 技术分析"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">分析参数</div>')
                        tech_ts_code = gr.Dropdown(
                            label="股票代码",
                            choices=STOCK_OPTIONS,
                            value="600519.SH"
                        )
                        analysis_type = gr.Dropdown(
                            label="分析类型",
                            choices=["MACD", "RSI", "布林带", "全部"],
                            value="全部"
                        )
                        analyze_btn = gr.Button("开始分析", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        analysis_result = gr.HTML("")

                with gr.Row():
                    analysis_chart = gr.Image(label="技术分析图表", height=400)

                analyze_btn.click(
                    fn=run_technical_analysis,
                    inputs=[tech_ts_code, analysis_type],
                    outputs=[analysis_result, analysis_chart]
                )

            # Tab 3: 风控指标
            with gr.TabItem("🛡️ 风控指标"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">风控参数</div>')
                        risk_ts_code = gr.Dropdown(
                            label="股票代码",
                            choices=STOCK_OPTIONS,
                            value="600519.SH"
                        )
                        initial_amount = gr.Number(
                            label="初始资金（元）",
                            value=100000
                        )
                        calc_risk_btn = gr.Button("计算风控指标", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        risk_result = gr.HTML("")

                with gr.Row():
                    risk_chart = gr.Image(label="风控分析图表", height=400)

                calc_risk_btn.click(
                    fn=run_risk_analysis,
                    inputs=[risk_ts_code, initial_amount],
                    outputs=[risk_result, risk_chart]
                )

            # Tab 4: 智能选股
            with gr.TabItem("🎯 智能选股"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">选股策略</div>')
                        strategy_type = gr.Dropdown(
                            label="选股策略",
                            choices=["趋势类", "价值类", "超短线", "全部"],
                            value="全部"
                        )
                        min_score = gr.Slider(
                            minimum=0,
                            maximum=100,
                            value=10,
                            step=5,
                            label="最低评分"
                        )
                        pick_btn = gr.Button("开始选股", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        pick_result = gr.HTML("")

                with gr.Row():
                    pick_chart = gr.Image(label="选股分析图表", height=400)

                with gr.Row():
                    pick_table = gr.DataFrame()

                pick_btn.click(
                    fn=run_stock_pick,
                    inputs=[strategy_type, min_score],
                    outputs=[pick_result, pick_chart, pick_table]
                )

            # Tab 5: 预测分析
            with gr.TabItem("🔮 预测分析"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">预测参数</div>')
                        pred_ts_code = gr.Dropdown(
                            label="股票代码",
                            choices=STOCK_OPTIONS,
                            value="600519.SH"
                        )
                        forecast_days = gr.Slider(
                            minimum=3,
                            maximum=30,
                            value=7,
                            step=1,
                            label="预测天数"
                        )
                        model_type = gr.Dropdown(
                            label="预测模型",
                            choices=["ARIMA", "Prophet", "全部"],
                            value="ARIMA"
                        )
                        predict_btn = gr.Button("开始预测", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        pred_result = gr.HTML("")

                with gr.Row():
                    pred_chart = gr.Image(label="预测分析图表", height=400)

                predict_btn.click(
                    fn=run_prediction,
                    inputs=[pred_ts_code, forecast_days, model_type],
                    outputs=[pred_result, pred_chart]
                )

            # Tab 6: ATR止损
            with gr.TabItem("🎚️ ATR止损"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.HTML('<div class="card-header">止损参数</div>')
                        atr_ts_code = gr.Dropdown(
                            label="股票代码",
                            choices=STOCK_OPTIONS,
                            value="600519.SH"
                        )
                        atr_multiplier = gr.Slider(
                            minimum=1.5,
                            maximum=4.0,
                            value=2.5,
                            step=0.1,
                            label="ATR倍数"
                        )
                        account_value = gr.Number(
                            label="账户金额（元）",
                            value=100000
                        )
                        risk_percent = gr.Slider(
                            minimum=0.5,
                            maximum=5.0,
                            value=2.0,
                            step=0.1,
                            label="单笔风险比例（%）"
                        )
                        atr_btn = gr.Button("计算止损位", variant="primary", size="sm")

                    with gr.Column(scale=2):
                        atr_result = gr.HTML("")

                with gr.Row():
                    atr_chart = gr.Image(label="ATR止损图表", height=400)

                atr_btn.click(
                    fn=run_atr_analysis,
                    inputs=[atr_ts_code, atr_multiplier, account_value, risk_percent],
                    outputs=[atr_result, atr_chart]
                )

            # Tab 7: AI助手
            with gr.TabItem("🤖 AI助手"):
                gr.HTML("""
                <div class="card" style="text-align: center; padding: 20px; margin-bottom: 16px;">
                    <p style="color: #a0b4c8; margin-bottom: 16px;">
                        基于通义千问大模型，理解您的量化分析需求，自动调用各种分析工具
                    </p>
                    <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; margin-bottom: 16px;">
                        <span class="tag tag-blue">SQL查询</span>
                        <span class="tag tag-blue">技术分析</span>
                        <span class="tag tag-blue">风控指标</span>
                        <span class="tag tag-blue">智能选股</span>
                        <span class="tag tag-blue">价格预测</span>
                        <span class="tag tag-blue">新闻分析</span>
                    </div>
                    <p style="color: #6b7c93; font-size: 12px;">
                        提示：您可以用自然语言描述您的分析需求
                    </p>
                </div>
                """)

                chat_input = gr.Textbox(
                    label="输入您的分析需求",
                    placeholder="如：分析贵州茅台最近一个月的走势和MACD指标",
                    lines=3
                )
                chat_btn = gr.Button("发送", variant="primary", size="sm")
                chat_output = gr.HTML("")

        # 底部信息
        gr.HTML(f"""
        <div class="footer" style="
            background: 
                repeating-linear-gradient(
                    45deg,
                    transparent,
                    transparent 10px,
                    rgba(33, 150, 243, 0.1) 10px,
                    rgba(33, 150, 243, 0.1) 20px
                ),
                repeating-linear-gradient(
                    -45deg,
                    transparent,
                    transparent 10px,
                    rgba(76, 175, 80, 0.1) 10px,
                    rgba(76, 175, 80, 0.1) 20px
                ),
                linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 100%);
        ">
            <p>nanobot 智能量化分析平台 | © {datetime.now().year} All Rights Reserved</p>
            <p style="margin-top: 8px;">
                <span class="tag tag-green">数据仅供参考</span>
                <span class="tag tag-red" style="margin-left: 8px;">股市有风险，投资需谨慎</span>
            </p>
        </div>
        """)

    return app

def main():
    """主函数"""
    app = create_ui()
    
    # 启动界面
    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True
    )

if __name__ == "__main__":
    main()
