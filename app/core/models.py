from typing import Optional

from pydantic import BaseModel, Field


class Project(BaseModel):
    name: str = ""
    description: str = ""


class ResumeProfile(BaseModel):
    name: Optional[str] = None
    skills: list[str] = []
    projects: list[Project] = []
    education: Optional[str] = None
    experience_years: float = 0.0
    summary: str = ""


class Message(BaseModel):
    role: str  # 'interviewer' | 'candidate'
    content: str
    score: Optional[float] = None


class Evaluation(BaseModel):
    score: float
    reason: str
    missing: list[str] = []


class InterviewSession(BaseModel):
    session_id: str
    role: str
    resume: ResumeProfile
    messages: list[Message] = []
    scores: list[float] = []
    round: int = 0
    state: str = "GREETING"
    weak_topics: list[str] = []
    next_topic: str = ""
    last_question: str = ""
    pending_answer: str = ""
