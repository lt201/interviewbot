"""面试编排器：Agent + 状态机混合编排（核心亮点）。

混合调度：LLM Agent 决策「出什么题 / 如何评分」，状态机负责合法流转兜底。
一次 SSE 调用可同时完成「评分上一轮回答 + 流式出下一题」；到达最大轮数后产出报告。
"""
from app.agents.questioner import ask as ask_question
from app.agents.scorer import score as score_answer
from app.agents.summarizer import build as build_report
from app.config import settings
from app.core.models import InterviewSession, Message
from app.core.state import InterviewState, StateMachine
from app.guardrails import input_guard, pii
from app.observability.tracer import record


def _chunk_text(text: str, size: int = 4):
    """把文本切成小块以模拟流式输出。"""
    return [text[i : i + size] for i in range(0, len(text), size)]


class InterviewOrchestrator:
    def __init__(self, session: InterviewSession | None = None):
        # 状态机必须随会话持久化：从 session.state 恢复，避免每次调用都重置为 GREETING
        initial = InterviewState(session.state) if session and session.state else InterviewState.GREETING
        self.sm = StateMachine(initial)

    async def ask_first_question(self, session: InterviewSession) -> str:
        self.sm.transition(InterviewState.ASK)
        question = await ask_question(session)
        session.last_question = question
        session.messages.append(Message(role="interviewer", content=question))
        self.sm.transition(InterviewState.LISTEN)
        return question

    async def next_turn(self, session: InterviewSession, user_msg: str = ""):
        # 1) 若收到候选人回答，先评分
        if user_msg.strip() and self.sm.is_(InterviewState.LISTEN):
            # 输入护栏：空内容 / 超长 / 提示注入拦截
            guard = input_guard.check(user_msg)
            if not guard.ok:
                yield {"type": "hint", "payload": {"message": guard.message}}
                return
            self.sm.transition(InterviewState.SCORE)
            evaluation = await score_answer(session.last_question, user_msg)
            record(session.session_id, "score", score=evaluation.score, round=session.round)
            session.scores.append(evaluation.score)
            session.messages.append(
                Message(role="candidate", content=user_msg, score=evaluation.score)
            )
            yield {"type": "score", "payload": evaluation.model_dump()}
            session.round += 1

            if session.round >= settings.max_rounds:
                report = await build_report(session)
                self.sm.transition(InterviewState.REPORT)
                yield {"type": "report", "payload": report}
                self.sm.transition(InterviewState.DONE)
                return

        # 2) 出题（首轮或评分后）
        if self.sm.is_(InterviewState.GREETING) or self.sm.is_(InterviewState.SCORE):
            self.sm.transition(InterviewState.ASK)
            question = await ask_question(session)
            question = pii.mask(question)  # 流式输出前 PII 脱敏
            session.last_question = question
            record(session.session_id, "ask", topic=session.next_topic)
            session.messages.append(Message(role="interviewer", content=question))
            for chunk in _chunk_text(question):
                yield {"type": "question_delta", "payload": {"delta": chunk}}
            yield {"type": "question_done", "payload": {"content": question}}
            self.sm.transition(InterviewState.LISTEN)
