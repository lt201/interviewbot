"""面试状态机：约束合法的状态流转，Agent 决策 + 状态机兜底。"""
from enum import Enum


class InterviewState(str, Enum):
    GREETING = "GREETING"
    ASK = "ASK"
    LISTEN = "LISTEN"
    SCORE = "SCORE"
    REPORT = "REPORT"
    DONE = "DONE"


TRANSITIONS = {
    InterviewState.GREETING: [InterviewState.ASK],
    InterviewState.ASK: [InterviewState.LISTEN],
    InterviewState.LISTEN: [InterviewState.SCORE],
    InterviewState.SCORE: [InterviewState.ASK, InterviewState.REPORT],
    InterviewState.REPORT: [InterviewState.DONE],
    InterviewState.DONE: [],
}


class InvalidTransitionError(Exception):
    pass


class StateMachine:
    def __init__(self, initial: InterviewState = InterviewState.GREETING):
        self.state = initial

    def is_(self, s: InterviewState) -> bool:
        return self.state == s

    def can(self, s: InterviewState) -> bool:
        return s in TRANSITIONS.get(self.state, [])

    def transition(self, s: InterviewState) -> None:
        if not self.can(s):
            raise InvalidTransitionError(f"非法状态转移：{self.state} -> {s}")
        self.state = s
