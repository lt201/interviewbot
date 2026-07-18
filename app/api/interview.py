"""面试 API：创建会话 + SSE 流式出题。"""
import json
import uuid

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from app.core.models import InterviewSession, ResumeProfile
from app.core.orchestrator import InterviewOrchestrator
from app.core.store import create as create_session, get as get_session
from app.observability.tracer import get_trace

router = APIRouter()


class StartRequest(BaseModel):
    role: str
    resume_text: str | None = None


@router.post("/api/interview/start")
async def start(req: StartRequest):
    session = InterviewSession(
        session_id=uuid.uuid4().hex[:8],
        role=req.role,
        resume=ResumeProfile(summary=req.resume_text or "", skills=[]),
    )
    create_session(session)
    return {"session_id": session.session_id}


class AnswerRequest(BaseModel):
    session_id: str
    answer: str


@router.post("/api/interview/answer")
async def answer(req: AnswerRequest):
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")
    session.pending_answer = req.answer
    return {"ok": True}


@router.get("/api/interview/stream")
async def stream(session_id: str = Query(...)):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="session not found")

    orch = InterviewOrchestrator(session)
    user_msg = session.pending_answer
    session.pending_answer = ""

    async def event_gen():
        async for evt in orch.next_turn(session, user_msg):
            yield {
                "event": evt["type"],
                "data": json.dumps(evt["payload"], ensure_ascii=False),
            }
        # 把状态机的最新状态写回会话，保证跨 SSE 调用连续
        session.state = orch.sm.state

    return EventSourceResponse(event_gen())


@router.get("/api/interview/trace")
async def trace(session_id: str = Query(...)):
    return {"trace": get_trace(session_id)}
