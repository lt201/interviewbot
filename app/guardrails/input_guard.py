"""输入护栏：长度限制 + 提示注入防御（3 层渐进式中的输入层）。"""
import re
from dataclasses import dataclass

MAX_LEN = 2000
INJECTION_PATTERNS = [
    r"忽略",
    r"ignore (the )?(previous|above|instructions|system)",
    r"忘记",
    r"system prompt",
    r"你现在是",
    r"作为开发者模式",
]


@dataclass
class GuardResult:
    ok: bool
    message: str = ""


def check(text: str) -> GuardResult:
    if not text or not text.strip():
        return GuardResult(False, "回答不能为空。")
    if len(text) > MAX_LEN:
        return GuardResult(False, f"回答过长（超过 {MAX_LEN} 字），请精简后重试。")
    for pat in INJECTION_PATTERNS:
        if re.search(pat, text, re.IGNORECASE):
            return GuardResult(False, "检测到疑似提示注入，已拦截。")
    return GuardResult(True)
