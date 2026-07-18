"""可观测性：轻量追踪（token/延迟），LangFuse 风格、可降级。

- 内存版：按 session 记录事件，供 /api/interview/trace 查询（演示用）。
- 可选 LangFuse：若安装并配置了 LANGFUSE_* 环境变量，则同步上报。
"""
import time

from app.config import settings

_traces: dict[str, list] = {}

try:
    from langfuse import Langfuse

    _lf = Langfuse() if (settings.llm_mode == "api") else None
except Exception:  # pragma: no cover - 未安装 langfuse 时仅用内存追踪
    _lf = None


def record(session_id: str, name: str, **data):
    rec = {"event": name, "ts": round(time.time(), 3), **data}
    _traces.setdefault(session_id, []).append(rec)
    if _lf is not None:
        try:
            _lf.trace_event(name, metadata=data)
        except Exception:
            pass
    return rec


def get_trace(session_id: str):
    return _traces.get(session_id, [])
