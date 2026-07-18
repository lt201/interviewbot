"""评分 Agent：对候选人的单轮回答打分（0-10）并给出依据与缺失点。"""
from app.core.llm import LLMClient, extract_json
from app.core.models import Evaluation

llm = LLMClient()


async def score(question: str, answer: str) -> Evaluation:
    prompt = (
        f"面试题：{question}\n"
        f"候选人回答：{answer}\n\n"
        "请对回答打分(0-10，允许一位小数)，并给出评分依据与可改进点。\n"
        '只输出 JSON：{"score": float, "reason": str, "missing": [str]}'
    )
    raw = await llm.complete(prompt, system="你是严格的面试官评分官，只输出 JSON。", json_mode=True)
    return Evaluation(**extract_json(raw))
