from pydantic import BaseModel
from typing import Optional


class AnalysisRequest(BaseModel):
    query: Optional[str] = None
    factor: Optional[str] = None
    location: Optional[str] = None
    context: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class AnalysisResponse(BaseModel):
    analysis: str


class ChatResponse(BaseModel):
    reply: str
    session_id: str
