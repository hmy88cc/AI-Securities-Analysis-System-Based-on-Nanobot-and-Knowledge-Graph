# Nanobot 股票智能量化分析助手（知识图谱+量化分析+大模型投研）

## 一、项目概述

### 1.1 Nanobot 是什么

**Nanobot = 香港大学开源的「超轻量级纯 Python Agent 框架」**

| 维度 | 说明 |
|------|------|
| **体量** | 核心代码 ≈4000 行 |
| **依赖** | 极少（httpx/pydantic） |
| **模型绑定** | 不绑定任何模型 |
| **GUI** | 无内置GUI，可自由选择 |
| **配置方式** | `config.json` + `skills` + `AGENTS.md` |
| **主打特点** | 轻、快、干净、好改、好部署 |

**一句话概括**：Nanobot 是一个极简版的 Agent 引擎，只做核心功能：**循环、工具调用、技能加载、记忆**。

### 1.2 为什么选择 Nanobot 而非 Qwen-Agent

| 维度 | **Nanobot** | **Qwen-Agent** |
|------|-------------|----------------|
| 体量 | 超轻量（4000行） | 重型（几万行） |
| 依赖 | 极少 | 极多（torch/gradio/transformers） |
| Gradio 冲突 | **完全不会** | 高频冲突、版本卡死 |
| 模型绑定 | 不绑定任何模型 | 深度绑定通义千问 |
| 技能机制 | **原生三级渐进加载** | 靠插件、靠RAG |
| 二次开发 | 极易改源码 | 极难，耦合太深 |
| 环境稳定性 | **非常稳** | 经常崩、难维护 |

**本项目选型理由**：
1. 不会出现 Gradio 版本冲突
2. 能把 ARIMA、布林带、Prophet、SQL 查询、知识图谱做成干净的 Skills
3. 代码轻，能完全掌控
4. 环境稳定，部署到服务器不崩

### 1.3 知识图谱功能

本项目创新性地集成了**金融知识图谱**功能，基于 Neo4j 图数据库实现：

| 功能 | 示例提问 |
|------|---------|
| 股东关系查询 | "贵州茅台的股东有哪些？" |
| 持股查询 | "中国工商银行持有哪些股票？" |
| 概念股查询 | "人工智能概念股有哪些？" |
| 概念归属 | "贵州茅台属于哪些概念板块？" |
| 关联分析 | "和贵州茅台有相同股东的股票有哪些？" |

**技术栈**：Neo4j + Cypher + Py2neo/neo4j Python Driver

---

## 二、项目关键组成部分

```
CASE-ChatBI助手-nanobot-gui/
├── agent.py                 # nanobot 入口主程序
├── config.json              # nanobot 配置文件
├── AGENTS.md                # Agent 角色定义与技能说明
├── gui.py                   # Gradio 专业金融界面
├── stock_data.db           # SQLite 本地行情数据库
├── requirements.txt        # Python 依赖
├── lib/                     # 核心分析算法库
│   ├── sql_chart.py        # SQL查询与图表生成
│   ├── macd_analysis.py    # MACD技术分析
│   ├── arima_predict.py    # ARIMA价格预测
│   ├── bollinger_core.py   # 布林带分析
│   ├── risk_analysis.py    # 风控指标计算
│   ├── smart_pick.py       # 智能选股策略
│   ├── atr_stop_loss.py    # ATR止损策略
│   ├── chart_pro.py        # 专业金融图表样式
│   └── ...
├── skills/                  # nanobot 技能模块
│   ├── stock-sql/          # SQL查询技能
│   ├── macd-analysis/      # MACD分析技能
│   ├── arima-predict/      # ARIMA预测技能
│   ├── bollinger/          # 布林带技能
│   ├── risk-indicators/    # 风控指标技能
│   ├── smart-pick/         # 智能选股技能
│   ├── atr-stop-loss/      # ATR止损技能
│   ├── neo4j-query/        # 知识图谱查询技能（新增）
│   │   ├── SKILL.md        # 技能描述
│   │   └── scripts/
│   │       └── run_cypher.py # Cypher查询执行
│   └── ...
├── scripts/                 # 辅助脚本（新增）
│   └── build_knowledge_graph.py # 知识图谱构建脚本
├── memory/                  # nanobot 记忆存储
├── sessions/                # 会话存储
└── image_show/              # 生成的图表输出目录
```

---

## 三、知识图谱功能

### 3.1 功能概述

本项目集成了基于 Neo4j 的金融知识图谱，支持查询股票、股东、概念板块之间的关联关系。

### 3.2 图谱数据模型

**节点类型**：
- **Stock（股票）**：属性包括 ts_code（股票代码）、name（股票名称）、industry（行业）、list_date（上市日期）等
- **Holder（股东）**：属性包括 holder_name（股东名称）、hold_ratio（持股比例）等
- **Concept（概念板块）**：属性包括 concept_name（概念名称）、concept_desc（概念描述）等

**关系类型**：
- **参股**（Holder → Stock）：表示股东持有某股票
- **概念属于**（Stock → Concept）：表示股票属于某个概念板块

### 3.3 环境准备

1. 安装 Neo4j 数据库（https://neo4j.com/download/）
2. 启动 Neo4j 服务
3. 安装 Python 依赖：
   ```bash
   pip install neo4j -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

### 3.4 配置 Neo4j 连接

在 `config.json` 中添加：
```json
{
  "neo4j": {
    "uri": "bolt://localhost:7687",
    "user": "neo4j",
    "password": "your_password"
  }
}
```

### 3.5 构建知识图谱

首次使用需要构建图谱数据：
```bash
python scripts/build_knowledge_graph.py
```

该脚本会自动从 Tushare 获取股票基本信息、股东数据、概念板块数据并导入 Neo4j。

### 3.6 使用示例

启动 ChatBI 后，可以直接用自然语言提问：
- "贵州茅台的股东有哪些？"
- "中国工商银行持有哪些股票？"
- "人工智能概念股有哪些？"
- "贵州茅台属于哪些概念板块？"
- "和贵州茅台有相同股东的股票有哪些？"

---

## 四、数据来源：Tushare 获取股票信息

### 4.1 Tushare 简介

[Tushare](http://www.tushare.com/) 是一个免费、开源的 Python 财经数据接口包，提供了中国A股、期货、基金等金融数据。

### 4.2 数据获取方式

项目使用 Tushare Pro 接口获取以下数据：
- **日线行情**：开盘价、最高价、最低价、收盘价、成交量、成交额
- **涨跌幅度**：涨跌幅、涨跌额
- **股票基本信息**：股票名称、代码

### 4.3 数据库结构

数据存储在 `stock_data.db` (SQLite) 中，表结构如下：

```sql
CREATE TABLE stock_history (
    ts_code TEXT,          -- 股票代码 (如: 600519.SH)
    trade_date TEXT,      -- 交易日期 (格式: YYYY-MM-DD)
    open REAL,             -- 开盘价
    high REAL,             -- 最高价
    low REAL,              -- 最低价
    close REAL,            -- 收盘价
    pre_close REAL,         -- 前收价
    change REAL,            -- 涨跌额
    pct_chg REAL,           -- 涨跌幅(%)
    vol REAL,               -- 成交量
    amount REAL,            -- 成交额
    stock_name TEXT        -- 股票名称
);
```

### 4.4 示例股票代码

| 股票名称 | 股票代码 |
|---------|----------|
| 贵州茅台 | 600519.SH |
| 五粮液 | 000858.SZ |
| 国泰君安 | 601211.SH |
| 中芯国际 | 688981.SH |

---

## 五、Text to SQL 技术

### 5.1 技术概述

本项目使用 **Text to SQL** 技术让 AI 大模型能够理解用户的自然语言查询，并将其转换为可执行的 SQL 语句，从本地 SQLite 数据库中获取股票数据。

### 5.2 核心实现 (`lib/sql_chart.py`)

#### 5.2.1 动态日期处理

支持将自然语言日期表达转换为 SQL 可执行的日期字面量：

```python
def process_sql_for_standard_date(sql: str) -> str:
    """
    处理 SQL，将 DATE('now', ...) 等转为 YYYY-MM-DD 字面量
    支持:
    - '-1 month' → 上个月同日期
    - '-2 month' → 两月前
    - '-6 month' → 半年前
    - '-1 year' → 一年前
    - '-1 day' → 昨天
    - '+1 day' → 明天
    """
```

#### 5.2.2 SQL 执行与结果封装

```python
def run_exc_sql(sql: str, db_path: Path, workspace_root: Path) -> Dict[str, Any]:
    """
    执行 SQL，返回:
    - result: 查询结果列表
    - count: 记录数
    - table: Markdown 格式表格
    - chart: 自动生成的图表路径
    """
```

### 5.3 执行示例

用户输入（通过 AI 理解后生成）:
```sql
SELECT trade_date, close, pct_chg 
FROM stock_history 
WHERE ts_code = '600519.SH' AND trade_date >= DATE('now', '-1 month')
ORDER BY trade_date DESC
```

AI 自动处理日期转换后的实际执行:
```sql
SELECT trade_date, close, pct_chg 
FROM stock_history 
WHERE ts_code = '600519.SH' AND trade_date >= '2026-03-25'
ORDER BY trade_date DESC
```

---

## 六、程序流程

### 6.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                      用户交互层 (Gradio GUI)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │
│  │行情查询  │ │技术分析  │ │风控指标  │ │智能选股  │ │预测分析 │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬───┘ │
└───────┼────────────┼───────────┼───────────┼───────────┼─────────┘
        │            │           │           │           │
        ▼            ▼           ▼           ▼           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    技能脚本层 (Skills Scripts)                  │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │run_sql.py  │ │run_macd.py │ │run_risk.py │ │run_pick.py │   │
│  └─────┬──────┘ └─────┬──────┘ └─────┬──────┘ └─────┬──────┘   │
└────────┼──────────────┼──────────────┼──────────────┼───────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    核心算法库 (lib/)                             │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │sql_chart   │ │macd_analysis│ │risk_analysis│ │smart_pick  │   │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘   │
└─────────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    数据存储层 (stock_data.db)                    │
│                      SQLite 本地行情数据库                       │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 nanobot Agent 工作流程

```
用户输入 → nanobot AgentLoop → AI大模型(通义千问)
                                      │
                                      ▼
                              ┌───────────────┐
                              │  技能加载     │
                              │  (Skills)     │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  工具调用     │
                              │  (exec exec)  │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  执行脚本    │
                              │  (Skills/*)  │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  返回结果    │
                              │  (JSON+图表) │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  格式化输出  │
                              │  (Markdown)  │
                              └───────────────┘
```

### 6.3 Gradio GUI 交互流程

```
用户操作 → 点击按钮 → 执行处理函数 → 生成图表 → 返回HTML展示
           │
           ▼
    ┌──────────────┐
    │ query_stock │ → 行情查询
    │ run_technical_analysis │ → MACD/RSI/布林带
    │ run_risk_analysis │ → 风控指标
    │ run_stock_pick │ → 智能选股
    │ run_prediction │ → ARIMA/Prophet
    │ run_atr_analysis │ → ATR止损
    └──────────────┘
```

---

## 七、技术栈

### 7.1 核心技术

| 技术 | 用途 | 版本要求 |
|------|------|----------|
| **nanobot** | Agent 框架 | 主框架 |
| **Gradio** | Web GUI 界面 | >= 4.0 |
| **Neo4j** | 知识图谱数据库 | >= 4.0 |
| **SQLite** | 本地数据存储 | Python 内置 |

### 7.2 数据分析与可视化

| 技术 | 用途 | 版本要求 |
|------|------|----------|
| **pandas** | 数据处理 | 最新版 |
| **numpy** | 数值计算 | 最新版 |
| **matplotlib** | 图表生成 | 最新版 |
| **statsmodels** | ARIMA 统计模型 | 最新版 |
| **prophet** | 时间序列预测 | 最新版 |

### 7.3 依赖包清单 (`requirements.txt`)

```
pandas
numpy
matplotlib
statsmodels
prophet
gradio>=4.0
```

---

## 八、关键技术详解

### 8.1 SQL 查询与自动出图

**模块**: `lib/sql_chart.py`

**功能**:
- 执行用户查询的 SQL 语句
- 自动生成收盘价折线图
- 返回 Markdown 格式表格

**关键代码**:
```python
def generate_chart_png(df_sql: pd.DataFrame, save_path: Path) -> None:
    """生成股票收盘价折线图"""
    # 支持多股票对比
    # 自动日期轴标签
    # 输出高分辨率 PNG
```

---

### 8.2 MACD 技术分析

**模块**: `lib/macd_analysis.py`

**参数**:
| 参数 | 默认值 | 说明 |
|------|--------|------|
| fast EMA | 12日 | 快线周期 |
| slow EMA | 26日 | 慢线周期 |
| signal | 9日 | 信号线周期 |

**功能**:
- 计算 MACD 指标（快线、慢线、柱状图）
- 生成买卖信号
- 简易回测（买入10000元初始资金的收益率）
- 生成专业图表（K线+MACD）

**买卖信号判断**:
- **买入信号**: MACD线从下向上穿过信号线（金叉）
- **卖出信号**: MACD线从上向下穿过信号线（死叉）

---

### 8.3 RSI 相对强弱指标

**模块**: `skills/rsi-analysis/scripts/run_rsi.py`

**参数**:
| 参数 | 说明 |
|------|------|
| 周期 | 14日（默认） |

**功能**:
- 计算 RSI 值 (0-100)
- 超买超卖判断
  - RSI > 70: 超买区域
  - RSI < 30: 超卖区域
- 生成 RSI 图表

---

### 8.4 布林带 (Bollinger Bands)

**模块**: `lib/bollinger_core.py`

**参数**:
| 参数 | 默认值 | 说明 |
|------|--------|------|
| 窗口 | 20日 | 移动平均线周期 |
| 标准差倍数 | 2倍 | 布林带宽度 |

**功能**:
- 计算中轨（20日均线）
- 计算上轨（中轨 + 2倍标准差）
- 计算下轨（中轨 - 2倍标准差）
- 支撑阻力位分析
- 超买超卖信号

---

### 8.5 ARIMA 价格预测

**模块**: `lib/arima_predict.py`

**参数**:
| 参数 | 说明 |
|------|------|
| ARIMA阶数 | (5,1,5) |
| 预测天数 | 可配置（默认7天） |

**功能**:
- 使用 ARIMA 模型进行时间序列预测
- 生成预测价格及置信区间
- 自动生成历史+预测对比图

**局限性说明**:
| 局限性 | 说明 |
|--------|------|
| 预测周期 | ≤3天准确率较高 |
| 突发政策 | 不处理政策冲击 |
| 市场异常 | 极端行情失效 |

---

### 8.6 Prophet 周期分析

**模块**: `lib/prophet_core.py`

**功能**:
- 趋势分解
- 周季节性效应
- 年季节性效应
- 周期规律识别

**适用场景**: 具有明显周期规律的数据分析

---

### 8.7 风控指标

**模块**: `lib/risk_analysis.py`

#### 7.7.1 最大回撤 (Max Drawdown)
```python
def calculate_max_drawdown(prices: List[float]) -> Dict[str, Any]:
    """
    计算最大回撤
    - max_drawdown: 最大回撤幅度(%)
    - peak_price: 峰值价格
    - trough_price: 谷值价格
    """
```

#### 7.7.2 年化波动率 (Annualized Volatility)
```python
def calculate_annualized_volatility(prices: List[float]) -> Dict[str, Any]:
    """
    计算年化波动率
    - daily_volatility: 日波动率(%)
    - annualized_volatility: 年化波动率(%)
    """
```

#### 7.7.3 VaR 风险价值 (Value at Risk)
```python
def calculate_var(prices: List[float], confidence: float = 0.95) -> Dict[str, Any]:
    """
    95%置信度下最大单日损失
    """
```

#### 7.7.4 波动率异常检测
```python
def detect_volatility_anomaly(prices: List[float]) -> Dict[str, Any]:
    """
    比较近5日 vs 近20日波动率
    若比值 > 1.5 → 提示波动异常（政策/消息影响）
    """
```

---

### 8.8 智能选股策略

**模块**: `lib/smart_pick.py`

#### 7.8.1 趋势类策略
| 指标 | 权重 | 说明 |
|------|------|------|
| 均线多头排列 | 30分 | MA5 > MA10 > MA20 |
| 放量上涨 | 25分 | 成交量 > 5日均量2倍 |
| 近期涨幅 | 25分 | 涨幅×5 |
| 突破20日高点 | 20分 | 收盘价创新高 |

#### 7.8.2 价值类策略
| 指标 | 权重 | 说明 |
|------|------|------|
| 估值位置 | 40分 | 处于52周区间低位 |
| 稳定系数 | 30分 | 股价在MA20上的天数占比 |
| 近期涨跌 | 30分 | 1月涨幅合理(-10%~15%) |

#### 7.8.3 超短线策略
| 指标 | 权重 | 说明 |
|------|------|------|
| 放量反弹信号 | 50分 | 触及布林下轨+放量+上涨 |
| RSI超卖 | 30分 | RSI < 30 |
| 布林下轨信号 | 20分 | 刚触及布林下轨 |

---

### 8.9 ATR 止损策略

**模块**: `lib/atr_stop_loss.py`

**参数**:
| 参数 | 默认值 | 说明 |
|------|--------|------|
| ATR倍数 | 2.5 | 止损距离 |
| 单笔风险比例 | 2% | 每笔交易风险占比 |

**功能**:
- 计算 ATR（Average True Range）真实波幅
- 计算止损位 = 当前价 - ATR × 倍数
- 计算止盈位 = 当前价 + ATR × 倍数 × 风险收益比
- 仓位管理建议（买入股数、最大风险金额）

---

## 九、界面展示 (Gradio GUI)

### 9.1 界面特点

- **专业金融软件风格**：深蓝黑配色，涨跌颜色区分
- **蓝绿渐变斜纹背景**：增强视觉效果
- **Tab 页面设计**：7个功能模块清晰分类
  - 📊 行情查询
  - 🔬 技术分析
  - 🛡️ 风控指标
  - 🎯 智能选股
  - 🔮 预测分析
  - 🎚️ ATR止损
  - 🤖 AI助手

### 9.2 样式技术

```css
/* 蓝绿渐变斜纹格子背景 */
.striped-bg {
    background-image: 
        repeating-linear-gradient(45deg, ...),
        repeating-linear-gradient(-45deg, ...),
        linear-gradient(135deg, #e3f2fd 0%, #e8f5e9 100%);
}
```

---

## 十、环境配置

### 10.1 环境变量

```bash
# 设置通义千问 API Key
export DASHSCOPE_API_KEY="your_api_key_here"

# 可选：Tavily 搜索 API（用于联网查询新闻）
export TAVILY_API_KEY="your_tavily_api_key"
```

### 10.2 配置文件 (`config.json`)

```json
{
  "agents": {
    "defaults": {
      "model": "qwen3-max-2026-01-23",
      "provider": "dashscope",
      "max_tool_iterations": 50,
      "timezone": "Asia/Shanghai"
    }
  },
  "providers": {
    "dashscope": {
      "api_key": ""
    }
  }
}
```

---

## 十一、运行方式

### 11.1 启动 GUI 界面
```bash
python gui.py
# 访问 http://127.0.0.1:7860
```

### 11.2 启动 nanobot 交互模式
```bash
python agent.py
```

### 11.3 单次查询
```bash
python agent.py -m "查询贵州茅台最近一个月的收盘价走势"
```

---

## 十二、政策风险声明

**所有预测与分析结果后必须附加以下声明**：

> 【政策风险修正】本预测基于历史价格走势，未纳入宏观政策、行业监管、突发公告等外部因素。A股受政策影响显著，预测结果仅供参考，不构成投资依据。

---

## 十三、项目总结

| 项目 | 内容 |
|------|------|
| **框架** | nanobot 超轻量 Agent 框架 |
| **界面** | Gradio 专业金融风格 |
| **数据来源** | Tushare 股票数据 → SQLite |
| **知识图谱** | Neo4j 图数据库（股东关系、概念股） |
| **AI模型** | 通义千问 qwen3-max |
| **核心技术** | Text to SQL / MACD / ARIMA / 风控指标 / 智能选股 / 知识图谱 |
| **部署** | 本地/服务器均可，无 Gradio 冲突 |

**核心优势**：
1. 环境干净，不会与其他项目冲突
2. 技能模块化，易于扩展
3. 专业金融界面，用户体验好
4. 本地数据存储，无 API 调用限制
5. 集成知识图谱，支持股东关系、概念股等复杂关联查询
