"""终报告生成 Agent：综合多轮得分与对话，生成自然语言评估报告。

mock 模式下降级为模板报告；api 模式由 LLM 生成更具洞察的评价。
"""
from app.core.llm import LLMClient

llm = LLMClient()


async def build(session) -> dict:
    scores = session.scores
    avg = sum(scores) / len(scores) if scores else 0.0

    prompt = (
        f"候选人共完成 {session.round} 轮面试，逐轮得分：{scores}。\n"
        f"岗位：{session.role}\n简历摘要：{session.resume.summary}\n"
        "请输出一份面试评估，包含：整体评价、优势、待改进点、下一步备考建议。"
    )
    report_text = await llm.complete(prompt, system="你是面试评估专家，评价客观、可操作。")

    return {
        "average_score": round(avg, 2),
        "rounds": session.round,
        "scores": scores,
        "report": report_text,
    }
