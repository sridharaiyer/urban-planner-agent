import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.agents import (
    build_chat_agent,
    build_location_agent,
    build_recommendation_agent,
    build_summary_agent,
    build_temporal_agent,
)
from backend.models import AnalysisRequest, AnalysisResponse, ChatRequest, ChatResponse
from backend.search_engine import initialize as init_search

load_dotenv()

app = FastAPI(title="Monroe County Crash Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict to your Vercel domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- lazy agent cache ----
_agents: dict = {}


def _get_agent(name: str):
    if name not in _agents:
        _agents[name] = {
            "summary": build_summary_agent,
            "temporal": build_temporal_agent,
            "location": build_location_agent,
            "recommendation": build_recommendation_agent,
            "chat": build_chat_agent,
        }[name]()
    return _agents[name]


async def _run_agent(agent_name: str, user_message: str, config: dict | None = None) -> str:
    agent = _get_agent(agent_name)
    result = await agent.ainvoke({"messages": [("user", user_message)]}, config=config)
    return result["messages"][-1].content


# ---- startup ----
@app.on_event("startup")
async def startup():
    init_search()  # pre-build TF-IDF index


# ---- endpoints ----
@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/analyze/summary", response_model=AnalysisResponse)
async def analyze_summary(req: AnalysisRequest):
    query = req.query or "Provide a comprehensive summary of all crash data."
    return AnalysisResponse(analysis=await _run_agent("summary", query))


@app.post("/api/analyze/temporal", response_model=AnalysisResponse)
async def analyze_temporal(req: AnalysisRequest):
    query = req.query or "Analyze temporal patterns: peak hours, seasonal trends, weekend vs weekday, and year-over-year changes."
    return AnalysisResponse(analysis=await _run_agent("temporal", query))


@app.post("/api/analyze/location", response_model=AnalysisResponse)
async def analyze_location(req: AnalysisRequest):
    query = req.query or "Identify the most dangerous crash locations and patterns."
    if req.location:
        query += f" Focus on location: {req.location}"
    return AnalysisResponse(analysis=await _run_agent("location", query))


@app.post("/api/analyze/recommendations", response_model=AnalysisResponse)
async def analyze_recommendations(req: AnalysisRequest):
    query = req.query or "Recommend infrastructure interventions to reduce crashes."
    if req.factor:
        query += f" Focus on addressing: {req.factor}"
    if req.context:
        query += (
            "\n\n--- PRIOR ANALYSIS FROM OTHER AGENTS ---\n"
            f"{req.context}\n"
            "--- END PRIOR ANALYSIS ---\n\n"
            "Use the findings above as your primary input. "
            "You may call tools to gather additional details if needed."
        )
    return AnalysisResponse(analysis=await _run_agent("recommendation", query))


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": session_id}}
    reply = await _run_agent("chat", req.message, config=config)
    return ChatResponse(reply=reply, session_id=session_id)
