"""RAG 检索：根据岗位与考察方向召回相关题目，作为出题 Agent 的上下文。"""
from app.rag.question_bank import SEED_BANK, get_collection


def retrieve(role: str, topic: str, top_k: int = 3) -> str:
    col = get_collection()
    if col is not None:
        res = col.query(query_texts=[f"{role} {topic}"], n_results=top_k)
        docs = res["documents"][0]
        return "\n".join(f"- {d}" for d in docs)

    # 内存回退：先按 岗位+方向 精确匹配，再按 方向 匹配
    exact = [b for b in SEED_BANK if b["role"] == role and b["topic"] == topic]
    topical = [b for b in SEED_BANK if b["topic"] == topic and b not in exact]
    picked = (exact + topical)[:top_k]
    return "\n".join(f"- {b['question']}" for b in picked)
