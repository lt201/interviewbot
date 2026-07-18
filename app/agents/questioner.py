"""出题 Agent：根据岗位、简历强弱项与（可选）题库上下文，产出下一道面试题。

体现「Agent 决策层」：自行选择本轮考察方向，可结合简历项目追问。
"""
from app.core.llm import LLMClient
from app.core.models import InterviewSession
from app.rag.retriever import retrieve

llm = LLMClient()

# 不同岗位的考察方向池（示例，可扩展 / 后续由 RAG 题库驱动）
ROLE_TOPICS = {
    "后端": ["语言基础", "数据库与 SQL", "网络与 HTTP", "缓存与并发", "系统设计"],
    "前端": ["JavaScript 基础", "框架原理", "性能优化", "工程化"],
    "算法": ["数据结构", "复杂度分析", "动态规划", "图论"],
}


async def ask(session: InterviewSession, ctx: str = "") -> str:
    topics = ROLE_TOPICS.get(session.role, ROLE_TOPICS["后端"])
    next_topic = topics[session.round % len(topics)]
    session.next_topic = next_topic

    # RAG：按岗位+方向召回题库题目作为出题上下文
    if not ctx:
        ctx = retrieve(session.role, next_topic)

    prompt = (
        f"你是面试官，正在面试「{session.role}」岗位候选人。\n"
        f"候选人简历摘要：{session.resume.summary}\n"
        f"已掌握技能：{', '.join(session.resume.skills)}\n"
        f"本轮考察方向：{next_topic}\n"
    )
    if ctx:
        prompt += f"题库参考：\n{ctx}\n"
    prompt += "请出一道考察该方向的题目，可结合简历中的项目追问。只输出题目本身，不要给出答案。"
    return await llm.complete(prompt, system="你是资深技术面试官，出题严谨、贴合岗位。")
