# nanobot AI Quantitative Stock Analysis Assistant (with Knowledge Graph)

## 1. Project Overview

### 1.1 What is Nanobot

**Nanobot = An ultra-lightweight pure Python Agent framework open-sourced by the University of Hong Kong**

| Dimension | Description |
|-----------|-------------|
| **Size** | Core code ≈4000 lines |
| **Dependencies** | Minimal (httpx/pydantic) |
| **Model Binding** | Not bound to any specific model |
| **GUI** | No built-in GUI, freely customizable |
| **Configuration** | `config.json` + `skills` + `AGENTS.md` |
| **Key Features** | Lightweight, fast, clean, easy to modify and deploy |

**In one sentence**: Nanobot is a minimalist Agent engine that focuses on core functionality: **loop, tool invocation, skill loading, and memory**.

### 1.2 Why Choose Nanobot over Qwen-Agent

| Dimension | **Nanobot** | **Qwen-Agent** |
|-----------|-------------|----------------|
| Size | Ultra-lightweight (4000 lines) | Heavyweight (tens of thousands of lines) |
| Dependencies | Minimal | Extensive (torch/gradio/transformers) |
| Gradio Conflicts | **None** | Frequent conflicts, version lockups |
| Model Binding | Not bound to any model | Deeply bound to Tongyi Qwen |
| Skill Mechanism | **Native three-level progressive loading** | Relies on plugins and RAG |
| Secondary Development | Very easy to modify source code | Very difficult, deep coupling |
| Environment Stability | **Very stable** | Often crashes, hard to maintain |

**Why we chose Nanobot**:
1. No Gradio version conflicts
2. Can cleanly implement ARIMA, Bollinger Bands, Prophet, SQL queries, and Knowledge Graph as Skills
3. Lightweight codebase, full control
4. Stable environment, reliable server deployment

### 1.3 Knowledge Graph Feature

This project innovatively integrates a **Financial Knowledge Graph** feature based on Neo4j graph database:

| Feature | Example Query |
|---------|---------------|
| Shareholder Query | "Who are the shareholders of Kweichow Moutai?" |
| Holdings Query | "What stocks does ICBC hold?" |
| Concept Stock Query | "What are the AI concept stocks?" |
| Concept Attribution | "Which concept boards does Kweichow Moutai belong to?" |
| Relationship Analysis | "What stocks share the same shareholders as Kweichow Moutai?" |

**Tech Stack**: Neo4j + Cypher + neo4j Python Driver

---

## 2. Project Structure

```
CASE-ChatBI助手-nanobot-gui/
├── agent.py                 # nanobot entry main program
├── config.json              # nanobot configuration file
├── AGENTS.md                # Agent role definition and skill description
├── gui.py                   # Gradio professional financial interface
├── stock_data.db           # SQLite local market database
├── requirements.txt        # Python dependencies
├── lib/                     # Core analysis algorithm library
│   ├── sql_chart.py        # SQL query and chart generation
│   ├── macd_analysis.py    # MACD technical analysis
│   ├── arima_predict.py    # ARIMA price prediction
│   ├── bollinger_core.py   # Bollinger Bands analysis
│   ├── risk_analysis.py    # Risk indicator calculation
│   ├── smart_pick.py       # Smart stock picking strategy
│   ├── atr_stop_loss.py    # ATR stop-loss strategy
│   ├── chart_pro.py        # Professional financial chart styling
│   └── ...
├── skills/                  # nanobot skill modules
│   ├── stock-sql/          # SQL query skill
│   ├── macd-analysis/      # MACD analysis skill
│   ├── arima-predict/      # ARIMA prediction skill
│   ├── bollinger/          # Bollinger Bands skill
│   ├── risk-indicators/    # Risk indicators skill
│   ├── smart-pick/         # Smart stock picking skill
│   ├── atr-stop-loss/      # ATR stop-loss skill
│   ├── neo4j-query/        # Knowledge graph query skill (NEW)
│   │   ├── SKILL.md        # Skill description
│   │   └── scripts/
│   │       └── run_cypher.py # Cypher query execution
│   └── ...
├── scripts/                 # Auxiliary scripts (NEW)
│   └── build_knowledge_graph.py # Knowledge graph construction script
├── memory/                  # nanobot memory storage
├── sessions/                # Session storage
└── image_show/              # Generated chart output directory
```

---

## 3. Knowledge Graph Feature (NEW)

### 3.1 Feature Overview

This project integrates a Neo4j-based financial knowledge graph, supporting queries for relationships between stocks, shareholders, and concept boards.

### 3.2 Graph Data Model

**Node Types**:
- **Stock**: Properties include ts_code (stock code), name (stock name), industry, list_date, etc.
- **Holder**: Properties include holder_name (shareholder name), hold_ratio (holding ratio), etc.
- **Concept**: Properties include concept_name (concept name), concept_desc (concept description), etc.

**Relationship Types**:
- **Hold** (Holder → Stock): Indicates a shareholder holds a stock
- **BelongsTo** (Stock → Concept): Indicates a stock belongs to a concept board

### 3.3 Environment Setup

1. Install Neo4j Database (https://neo4j.com/download/)
2. Start Neo4j service
3. Install Python dependencies:
   ```bash
   pip install neo4j
   ```

### 3.4 Configure Neo4j Connection

Add to `config.json`:
```json
{
  "neo4j": {
    "uri": "bolt://localhost:7687",
    "user": "neo4j",
    "password": "your_password"
  }
}
```

### 3.5 Build Knowledge Graph

First-time setup requires building the graph data:
```bash
python scripts/build_knowledge_graph.py
```

This script automatically fetches stock basic info, shareholder data, and concept board data from Tushare and imports them into Neo4j.

### 3.6 Usage Examples

After starting ChatBI, you can ask questions in natural language:
- "Who are the shareholders of Kweichow Moutai?"
- "What stocks does ICBC hold?"
- "What are the AI concept stocks?"
- "Which concept boards does Kweichow Moutai belong to?"
- "What stocks share the same shareholders as Kweichow Moutai?"

---

## 4. Data Source: Tushare Stock Data

### 4.1 Tushare Introduction

[Tushare](http://www.tushare.com/) is a free, open-source Python financial data interface package that provides China A-share, futures, funds, and other financial data.

### 4.2 Data Acquisition

The project uses Tushare Pro API to fetch:
- **Daily quotes**: Open, high, low, close prices, volume, amount
- **Price changes**: Change amount, change percentage
- **Stock basic info**: Stock name, code

### 4.3 Database Structure

Data is stored in `stock_data.db` (SQLite) with the following schema:

```sql
CREATE TABLE stock_history (
    ts_code TEXT,          -- Stock code (e.g., 600519.SH)
    trade_date TEXT,      -- Trade date (format: YYYY-MM-DD)
    open REAL,             -- Open price
    high REAL,             -- High price
    low REAL,              -- Low price
    close REAL,            -- Close price
    pre_close REAL,         -- Previous close price
    change REAL,            -- Change amount
    pct_chg REAL,           -- Change percentage (%)
    vol REAL,               -- Volume
    amount REAL,            -- Amount
    stock_name TEXT        -- Stock name
);
```

### 4.4 Example Stock Codes

| Stock Name | Stock Code |
|------------|------------|
| Kweichow Moutai | 600519.SH |
| Wuliangye | 000858.SZ |
| Guotai Junan | 601211.SH |
| SMIC | 688981.SH |

---

## 5. Text to SQL Technology

### 5.1 Overview

This project uses **Text to SQL** technology to enable AI models to understand user natural language queries and convert them into executable SQL statements to fetch stock data from the local SQLite database.

### 5.2 Core Implementation (`lib/sql_chart.py`)

#### 5.2.1 Dynamic Date Processing

Supports converting natural language date expressions into SQL executable date literals:

```python
def process_sql_for_standard_date(sql: str) -> str:
    """
    Process SQL, convert DATE('now', ...) to YYYY-MM-DD literals
    Supports:
    - '-1 month' → same date last month
    - '-2 month' → two months ago
    - '-6 month' → six months ago
    - '-1 year' → one year ago
    - '-1 day' → yesterday
    - '+1 day' → tomorrow
    """
```

#### 5.2.2 SQL Execution and Result Wrapping

```python
def run_exc_sql(sql: str, db_path: Path, workspace_root: Path) -> Dict[str, Any]:
    """
    Execute SQL, return:
    - result: Query result list
    - count: Record count
    - table: Markdown formatted table
    - chart: Auto-generated chart path
    """
```

### 5.3 Execution Example

User input (generated after AI understanding):
```sql
SELECT trade_date, close, pct_chg 
FROM stock_history 
WHERE ts_code = '600519.SH' AND trade_date >= DATE('now', '-1 month')
ORDER BY trade_date DESC
```

Actual execution after AI date conversion:
```sql
SELECT trade_date, close, pct_chg 
FROM stock_history 
WHERE ts_code = '600519.SH' AND trade_date >= '2026-03-25'
ORDER BY trade_date DESC
```

---

## 6. Program Flow

### 6.1 Overall Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Interaction Layer (Gradio GUI)         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │
│  │Quotes    │ │Technical │ │Risk      │ │Smart     │ │Predict  │ │
│  │Query     │ │Analysis  │ │Indicators│ │Picking   │ │Analysis │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬───┘ │
└───────┼────────────┼───────────┼───────────┼───────────┼─────────┘
        │            │           │           │           │
        ▼            ▼           ▼           ▼           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Skill Script Layer (Skills Scripts)           │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │run_sql.py  │ │run_macd.py │ │run_risk.py │ │run_pick.py │   │
│  └─────┬──────┘ └─────┬──────┘ └─────┬──────┘ └─────┬──────┘   │
└────────┼──────────────┼──────────────┼──────────────┼───────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Core Algorithm Library (lib/)                 │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │sql_chart   │ │macd_analysis│ │risk_analysis│ │smart_pick  │   │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘   │
└─────────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Storage Layer (stock_data.db)            │
│                      SQLite local market database                │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 nanobot Agent Workflow

```
User Input → nanobot AgentLoop → AI Model (Qwen)
                                      │
                                      ▼
                              ┌───────────────┐
                              │  Skill Load   │
                              │  (Skills)     │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  Tool Call    │
                              │  (exec)       │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  Execute      │
                              │  (Skills/*)   │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  Return       │
                              │  (JSON+Chart) │
                              └───────┬───────┘
                                      │
                                      ▼
                              ┌───────────────┐
                              │  Format       │
                              │  (Markdown)   │
                              └───────────────┘
```

### 6.3 Gradio GUI Interaction Flow

```
User Operation → Click Button → Execute Handler → Generate Chart → Return HTML Display
                │
                ▼
         ┌──────────────┐
         │ query_stock │ → Market query
         │ run_technical_analysis │ → MACD/RSI/Bollinger
         │ run_risk_analysis │ → Risk indicators
         │ run_stock_pick │ → Smart stock picking
         │ run_prediction │ → ARIMA/Prophet
         │ run_atr_analysis │ → ATR stop-loss
         └──────────────┘
```

---

## 7. Tech Stack

### 7.1 Core Technologies

| Technology | Purpose | Version |
|------------|---------|---------|
| **nanobot** | Agent Framework | Main framework |
| **Gradio** | Web GUI Interface | >= 4.0 |
| **Tongyi Qwen (Qwen)** | AI Large Model | qwen3-max |
| **SQLite** | Local Data Storage | Python built-in |
| **Neo4j** | Knowledge Graph Database | Latest |

### 7.2 Data Analysis & Visualization

| Technology | Purpose | Version |
|------------|---------|---------|
| **pandas** | Data Processing | Latest |
| **numpy** | Numerical Computing | Latest |
| **matplotlib** | Chart Generation | Latest |
| **statsmodels** | ARIMA Statistical Model | Latest |
| **prophet** | Time Series Prediction | Latest |

### 7.3 Dependencies (`requirements.txt`)

```
pandas
numpy
matplotlib
statsmodels
prophet
gradio>=4.0
neo4j
```

---

## 8. Key Technologies

### 8.1 SQL Query & Auto Chart Generation

**Module**: `lib/sql_chart.py`

**Features**:
- Execute user SQL queries
- Auto-generate close price line charts
- Return Markdown formatted tables

---

### 8.2 MACD Technical Analysis

**Module**: `lib/macd_analysis.py`

**Parameters**:
| Parameter | Default | Description |
|-----------|---------|-------------|
| Fast EMA | 12 days | Fast line period |
| Slow EMA | 26 days | Slow line period |
| Signal | 9 days | Signal line period |

**Features**:
- Calculate MACD indicators (fast line, slow line, histogram)
- Generate buy/sell signals
- Simple backtesting (initial capital of 10000 yuan return rate)
- Generate professional charts (K-line + MACD)

---

### 8.3 RSI Relative Strength Index

**Module**: `skills/rsi-analysis/scripts/run_rsi.py`

**Features**:
- Calculate RSI value (0-100)
- Overbought/Oversold judgment
  - RSI > 70: Overbought zone
  - RSI < 30: Oversold zone
- Generate RSI chart

---

### 8.4 Bollinger Bands

**Module**: `lib/bollinger_core.py`

**Parameters**:
| Parameter | Default | Description |
|-----------|---------|-------------|
| Window | 20 days | Moving average period |
| Std Dev Multiplier | 2x | Bollinger Band width |

**Features**:
- Calculate middle band (20-day MA)
- Calculate upper band (middle + 2 std dev)
- Calculate lower band (middle - 2 std dev)
- Support/resistance analysis
- Overbought/oversold signals

---

### 8.5 ARIMA Price Prediction

**Module**: `lib/arima_predict.py`

**Parameters**:
| Parameter | Description |
|-----------|-------------|
| ARIMA Order | (5,1,5) |
| Prediction Days | Configurable (default 7 days) |

**Features**:
- Time series prediction using ARIMA model
- Generate predicted prices with confidence intervals
- Auto-generate history + prediction comparison chart

---

### 8.6 Prophet Cycle Analysis

**Module**: `lib/prophet_core.py`

**Features**:
- Trend decomposition
- Weekly seasonal effects
- Annual seasonal effects
- Cycle pattern recognition

---

### 8.7 Risk Indicators

**Module**: `lib/risk_analysis.py`

#### 8.7.1 Max Drawdown
```python
def calculate_max_drawdown(prices: List[float]) -> Dict[str, Any]:
    """
    Calculate maximum drawdown
    - max_drawdown: Maximum drawdown percentage (%)
    - peak_price: Peak price
    - trough_price: Trough price
    """
```

#### 8.7.2 Annualized Volatility
```python
def calculate_annualized_volatility(prices: List[float]) -> Dict[str, Any]:
    """
    Calculate annualized volatility
    - daily_volatility: Daily volatility (%)
    - annualized_volatility: Annualized volatility (%)
    """
```

#### 8.7.3 VaR (Value at Risk)
```python
def calculate_var(prices: List[float], confidence: float = 0.95) -> Dict[str, Any]:
    """
    Maximum single-day loss at 95% confidence level
    """
```

---

### 8.8 Smart Stock Picking Strategy

**Module**: `lib/smart_pick.py`

#### 8.8.1 Trend Strategy
| Indicator | Weight | Description |
|-----------|--------|-------------|
| MA Bullish Alignment | 30 pts | MA5 > MA10 > MA20 |
| Volume Surge | 25 pts | Volume > 2x 5-day average |
| Recent Gain | 25 pts | Gain × 5 |
| 20-day High Break | 20 pts | Close price hits new high |

#### 8.8.2 Value Strategy
| Indicator | Weight | Description |
|-----------|--------|-------------|
| Valuation Position | 40 pts | At 52-week low zone |
| Stability Coefficient | 30 pts | Days above MA20 ratio |
| Recent Change | 30 pts | 1-month gain reasonable (-10%~15%) |

---

### 8.9 ATR Stop-Loss Strategy

**Module**: `lib/atr_stop_loss.py`

**Parameters**:
| Parameter | Default | Description |
|-----------|---------|-------------|
| ATR Multiplier | 2.5 | Stop-loss distance |
| Risk Ratio per Trade | 2% | Risk percentage per trade |

**Features**:
- Calculate ATR (Average True Range)
- Calculate stop-loss level = current price - ATR × multiplier
- Calculate take-profit level = current price + ATR × multiplier × risk-reward ratio
- Position management suggestions (shares to buy, max risk amount)

---

## 9. Interface Display (Gradio GUI)

### 9.1 Interface Features

- **Professional financial software style**: Dark blue-black color scheme, color-coded for gains/losses
- **Blue-green gradient diagonal striped background**: Enhanced visual effect
- **Tab page design**: 7 functional modules clearly organized
  - 📊 Market Query
  - 🔬 Technical Analysis
  - 🛡️ Risk Indicators
  - 🎯 Smart Stock Picking
  - 🔮 Prediction Analysis
  - 🎚️ ATR Stop-Loss
  - 🤖 AI Assistant

---

## 10. Environment Configuration

### 10.1 Environment Variables

```bash
# Set Tongyi Qwen API Key
export DASHSCOPE_API_KEY="your_api_key_here"

# Optional: Tavily Search API (for news queries)
export TAVILY_API_KEY="your_tavily_api_key"
```

### 10.2 Configuration File (`config.json`)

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
  },
  "neo4j": {
    "uri": "bolt://localhost:7687",
    "user": "neo4j",
    "password": "your_password"
  }
}
```

---

## 11. Running the Project

### 11.1 Start GUI Interface
```bash
python gui.py
# Access http://127.0.0.1:7860
```

### 11.2 Start nanobot Interactive Mode
```bash
python agent.py
```

### 11.3 Single Query
```bash
python agent.py -m "Query Kweichow Moutai's close price trend for the past month"
```

---

## 12. Policy Risk Disclaimer

**All predictions and analysis results must include the following disclaimer**:

> 【Policy Risk Disclaimer】This prediction is based on historical price movements and does not account for macroeconomic policies, industry regulations, or sudden announcements. A-shares are significantly influenced by policy factors. Prediction results are for reference only and do not constitute investment advice.

---

## 13. Project Summary

| Item | Content |
|------|---------|
| **Framework** | nanobot ultra-lightweight Agent framework |
| **Interface** | Gradio professional financial style |
| **Data Source** | Tushare stock data → SQLite |
| **Knowledge Graph** | Neo4j graph database (shareholder relations, concept stocks) |
| **AI Model** | Tongyi Qwen qwen3-max |
| **Core Technologies** | Text to SQL / MACD / ARIMA / Risk Indicators / Smart Picking / Knowledge Graph |
| **Deployment** | Local/server, no Gradio conflicts |

**Core Advantages**:
1. Clean environment, no conflicts with other projects
2. Modular skills, easy to extend
3. Professional financial interface, good user experience
4. Local data storage, no API call limits
5. Integrated knowledge graph, supports complex relationship queries for shareholders and concept stocks
