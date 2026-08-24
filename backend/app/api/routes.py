from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agent.orchestrator import AgentOrchestrator

router = APIRouter(prefix="/api")

_orchestrator: AgentOrchestrator | None = None


def get_orchestrator() -> AgentOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    query: str
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    answer: str
    citations: list[dict]
    actions: list[dict]


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        orchestrator = get_orchestrator()
        history = [{"role": m.role, "content": m.content} for m in request.history]
        result = orchestrator.handle_query(request.query, history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
def status():
    from app.agent.tools import TOOLS

    orchestrator = get_orchestrator()
    return {
        "index_loaded": orchestrator.retriever is not None,
        "available_tools": [t["name"] for t in TOOLS],
    }
