# Urban Planner Agent

A multi-agent crash analysis application built with the **LangChain ecosystem** — designed as an educational reference for the **multi-agent design pattern**.

Uses Monroe County vehicle crash data (2003–2015) to demonstrate how specialized LLM agents can collaborate to analyze data, surface patterns, and recommend infrastructure interventions.

## Dashboard

![Dashboard](docs/dashboard.png)

## Architecture

```mermaid
graph TB
    UI[Dashboard UI + Chatbot] -->|HTTP| API[REST API]
    API --> S[Summary] & T[Temporal] & L[Location] & R[Recommendation] & C[Chat]
    S & T & L & R & C --> TOOLS[Shared Tools]
    S & T & L & R & C -->|LLM calls| LLM[OpenAI GPT-5-nano]
    TOOLS --> DATA[Pandas + TF-IDF] --> CSV[(CSV Dataset)]

    style UI fill:#22c55e,color:#fff
    style API fill:#f59e0b,color:#fff
    style S fill:#3b82f6,color:#fff
    style T fill:#3b82f6,color:#fff
    style L fill:#3b82f6,color:#fff
    style R fill:#3b82f6,color:#fff
    style C fill:#3b82f6,color:#fff
    style TOOLS fill:#8b5cf6,color:#fff
    style LLM fill:#ef4444,color:#fff
    style DATA fill:#8b5cf6,color:#fff
    style CSV fill:#ef4444,color:#fff
```

## Agent Orchestration

Five specialized agents are built with `create_agent()` from LangChain. Each agent follows a **ReAct loop** — the LLM decides which tool to call, observes the result, and repeats until it can produce a final answer. Under the hood, `create_agent()` compiles this loop into a LangGraph `StateGraph`, but this project does not construct any custom graphs directly.

```mermaid
graph TB
    REQ[User Request] --> ROUTER{API Router}

    ROUTER --> S[Summary Agent]
    ROUTER --> T[Temporal Agent]
    ROUTER --> L[Location Agent]
    ROUTER --> R[Recommendation Agent]
    ROUTER --> C[Chat Agent]

    subgraph ReAct["ReAct Loop (each agent)"]
        LLM[LLM] -->|tool call| TOOL[Tool Execution]
        TOOL -->|result| LLM
    end

    S & T & L & R & C --> ReAct
    C -.->|checkpointer| MEM[(MemorySaver)]
    ReAct -->|final answer| RESP[Response]

    style REQ fill:#22c55e,color:#fff
    style RESP fill:#22c55e,color:#fff
    style ROUTER fill:#f59e0b,color:#fff
    style LLM fill:#3b82f6,color:#fff
    style TOOL fill:#8b5cf6,color:#fff
    style MEM fill:#ef4444,color:#fff
```

### Agents

| Agent | Tools | Purpose |
|-------|-------|---------|
| **Summary** | `get_crash_statistics`, `get_primary_factor_analysis` | High-level data overview |
| **Temporal** | `get_temporal_analysis`, `get_primary_factor_analysis`, `get_injury_severity_analysis` | Time-based pattern analysis |
| **Location** | `get_location_hotspots`, `search_crash_records`, `get_primary_factor_analysis` | Dangerous intersection identification |
| **Recommendation** | `get_primary_factor_analysis`, `get_location_hotspots`, `get_temporal_analysis`, `get_injury_severity_analysis` | Infrastructure intervention suggestions |
| **Chat** | All 6 tools | Free-form Q&A with conversation memory |

### LangGraph usage

The only direct LangGraph import in this project is `MemorySaver` — used as a **checkpointer** for the Chat Agent to persist conversation history across turns via `thread_id`. The four analysis agents are stateless (no checkpointer) and run a fresh ReAct loop per request.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Agents | LangChain, LangGraph, OpenAI GPT-4o-mini |
| Backend | FastAPI, Pandas, scikit-learn (TF-IDF) |
| Frontend | Next.js, Tailwind CSS |
| Package Manager | uv |

## Quick Start

```bash
# Backend
uv sync
uv run uvicorn backend.main:app --port 8000

# Frontend
cd frontend && npm install && npm run dev
```

Set `OPENAI_API_KEY` in a `.env` file at the project root.
