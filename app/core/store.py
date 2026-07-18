"""会话存储（内存版，演示用）。生产可替换为 Redis。"""
from app.core.models import InterviewSession

_sessions: dict[str, InterviewSession] = {}


def get(session_id: str) -> InterviewSession | None:
    return _sessions.get(session_id)


def put(session: InterviewSession) -> None:
    _sessions[session.session_id] = session


def create(session: InterviewSession) -> InterviewSession:
    put(session)
    return session
