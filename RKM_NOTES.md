# TradingAgents Notes

## Setup

```bash
# Create conda environment
conda create -n tradingagents python=3.11 -y

# Activate and install
conda activate tradingagents
pip install -e .
```

## Run

```bash
source ~/anaconda3/etc/profile.d/conda.sh && conda activate tradingagents && tradingagents
```

## Configuration

`.env` file:
```
OPENROUTER_API_KEY=sk-or-v1-...
TRADINGAGENTS_LLM_PROVIDER=openrouter
TRADINGAGENTS_DEEP_THINK_LLM=anthropic/claude-sonnet-4
TRADINGAGENTS_QUICK_THINK_LLM=anthropic/claude-sonnet-4
FRED_API_KEY=...

# Skip interactive prompts
TRADINGAGENTS_OUTPUT_LANGUAGE=English
TRADINGAGENTS_MAX_DEBATE_ROUNDS=1
TRADINGAGENTS_MAX_RISK_ROUNDS=1
```

## Local Modifications

### Consolidated Debate Output (June 2026)
Modified researcher prompts to avoid repetition in debate reports:

**Files changed:**
- `tradingagents/agents/researchers/bull_researcher.py`
- `tradingagents/agents/researchers/bear_researcher.py`
- `tradingagents/agents/managers/research_manager.py`

**Changes:**
- Added "CRITICAL: Avoid repetition" instruction
- Changed output format from prose to bullet points
- Ask researchers to skip categories with no new points
- Research Manager now consolidates into deduplicated summary

---

# Architecture

## High-Level Overview

```mermaid
flowchart TB
    CLI[CLI / API] --> TG[TradingAgentsGraph]

    TG --> LLM[LLM Clients]
    TG --> Graph[LangGraph]
    TG --> Data[Data Flows]

    LLM --> OpenAI
    LLM --> Anthropic
    LLM --> Google
    LLM --> Others[...]

    Data --> yfinance
    Data --> AlphaVantage
    Data --> FRED
    Data --> Polymarket
```

## Agent Pipeline

```mermaid
flowchart TB
    Input[Ticker + Date]

    subgraph Analysts
        MA[Market]
        SA[Sentiment]
        NA[News]
        FA[Fundamentals]
    end

    subgraph Research
        Bull[Bull Case]
        Bear[Bear Case]
        Debate1((Debate))
        RM[Research Mgr]
    end

    Trader[Trader]

    subgraph Risk
        Agg[Aggressive]
        Con[Conservative]
        Neu[Neutral]
        Debate2((Debate))
        PM[Portfolio Mgr]
    end

    Output[Decision]

    Input --> Analysts
    MA --> Research
    SA --> Research
    NA --> Research
    FA --> Research

    Bull --> Debate1
    Bear --> Debate1
    Debate1 --> RM
    RM --> Trader

    Trader --> Risk
    Agg --> Debate2
    Con --> Debate2
    Neu --> Debate2
    Debate2 --> PM
    PM --> Output
```

## State Machine

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> Analysts

    state Analysts {
        Market
        Sentiment
        News
        Fundamentals
    }

    Analysts --> Research

    state Research {
        Bull --> Bear
        Bear --> Debate
        Debate --> Manager
    }

    Research --> Trading
    Trading --> RiskMgmt

    state RiskMgmt {
        Aggressive
        Conservative
        Neutral
        Discussion
        PortfolioMgr
    }

    RiskMgmt --> [*]
```

## Layer Dependencies

```mermaid
flowchart TB
    subgraph L1[CLI]
        cli[main.py]
    end

    subgraph L2[Graph]
        tg[TradingAgentsGraph]
        setup[GraphSetup]
        prop[Propagator]
    end

    subgraph L3[Agents]
        analysts[Analysts]
        researchers[Researchers]
        trader[Trader]
        risk[Risk Team]
    end

    subgraph L4[Utils]
        state[AgentState]
        memory[MemoryLog]
        schemas[Schemas]
    end

    subgraph L5[LLM]
        factory[Factory]
        clients[Clients]
    end

    subgraph L6[Data]
        flows[DataFlows]
        vendors[Vendors]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L2 --> L5
    L4 --> L6
```

## LLM Clients

```mermaid
classDiagram
    class Factory {
        create_client()
    }

    class BaseLLMClient {
        <<interface>>
        invoke()
        bind_tools()
    }

    class OpenAI
    class Anthropic
    class Google
    class Azure
    class Bedrock

    Factory --> BaseLLMClient
    BaseLLMClient <|-- OpenAI
    BaseLLMClient <|-- Anthropic
    BaseLLMClient <|-- Google
    BaseLLMClient <|-- Azure
    BaseLLMClient <|-- Bedrock
```

## Data Flow

```mermaid
flowchart TB
    subgraph Agents
        MA[Market]
        SA[Sentiment]
        NA[News]
        FA[Fundamentals]
    end

    subgraph Tools
        stock[get_stock_data]
        indicators[get_indicators]
        fundamentals[get_fundamentals]
        news[get_news]
        macro[get_macro]
    end

    subgraph Vendors
        yf[yfinance]
        av[AlphaVantage]
        fred[FRED]
        pm[Polymarket]
    end

    MA --> stock
    MA --> indicators
    SA --> news
    NA --> news
    NA --> macro
    FA --> fundamentals

    stock --> yf
    indicators --> yf
    fundamentals --> av
    news --> av
    macro --> fred
```

## Report Structure

```mermaid
flowchart TB
    root[save_path/]

    root --> a[1_analysts/]
    root --> r[2_research/]
    root --> t[3_trading/]
    root --> k[4_risk/]
    root --> p[5_portfolio/]
    root --> c[complete_report.md]

    a --> a1[market.md]
    a --> a2[sentiment.md]
    a --> a3[news.md]
    a --> a4[fundamentals.md]

    r --> r1[bull.md]
    r --> r2[bear.md]
    r --> r3[manager.md]

    t --> t1[trader.md]

    k --> k1[aggressive.md]
    k --> k2[conservative.md]
    k --> k3[neutral.md]

    p --> p1[decision.md]
```

## Persistence

```mermaid
flowchart TB
    TAG[TradingAgentsGraph]
    state[AgentState]

    subgraph Storage
        cp[Checkpoints]
        mem[Memory Log]
    end

    TAG -->|save state| cp
    cp --> db[TICKER.db]

    state -->|append| mem
    mem --> md[trading_memory.md]

    md -->|inject history| TAG
```
