"""流式输出 PII 脱敏：邮件 / 手机号等敏感信息替换为占位符。"""
import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(1[3-9]\d{9})(?!\d)")


def mask(text: str) -> str:
    return EMAIL_RE.sub("[EMAIL]", PHONE_RE.sub("[PHONE]", text))
