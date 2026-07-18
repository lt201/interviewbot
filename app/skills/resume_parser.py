"""简历解析 Skill：PDF/文本 → 结构化 ResumeProfile（工具调用 + LLM 抽取）。"""
import io

from app.core.llm import LLMClient, extract_json
from app.core.models import ResumeProfile

llm = LLMClient()

RESUME_INSTRUCTION = (
    "请抽取简历的结构化信息，只输出 JSON，不要包含解释文字。\n"
    '字段：{"name": str|null, "skills": [str], '
    '"projects": [{"name": str, "description": str}], '
    '"education": str|null, "experience_years": float, "summary": str}'
)


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    import pdfplumber

    chunks = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            chunks.append(page.extract_text() or "")
    return "\n".join(chunks)


async def parse_text(text: str) -> ResumeProfile:
    prompt = f"{RESUME_INSTRUCTION}\n\n简历文本：\n{text[:4000]}"
    raw = await llm.complete(prompt, system="你是简历解析助手，只输出 JSON。", json_mode=True)
    return ResumeProfile(**extract_json(raw))


async def parse_pdf(pdf_bytes: bytes) -> ResumeProfile:
    text = _extract_pdf_text(pdf_bytes)
    if not text.strip():
        raise ValueError("未能从 PDF 抽取到文本，请确认文件非扫描件。")
    return await parse_text(text)
