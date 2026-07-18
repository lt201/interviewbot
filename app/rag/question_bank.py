"""面试题库：种子题目 + ChromaDB 持久化（不可用时回退内存）。

演示 RAG 出题：把岗位/方向标签化存储，检索时按语义/标签召回相关题目作为出题上下文。
"""
from app.config import settings

# 种子题库（可扩展；真实项目可从文档/历史题批量灌入）
SEED_BANK = [
    {"role": "后端", "topic": "数据库与 SQL", "question": "InnoDB 为什么用 B+ 树而不是哈希索引？",
     "hint": "范围查询友好、磁盘 IO 少、叶子节点有序"},
    {"role": "后端", "topic": "数据库与 SQL", "question": "什么是覆盖索引？什么情况下会回表？",
     "hint": "索引已包含查询列则无需回表"},
    {"role": "后端", "topic": "缓存与并发", "question": "缓存与数据库一致性如何保证？先删缓存还是先更新库？",
     "hint": "延迟双删 / 先更新库再删缓存"},
    {"role": "后端", "topic": "网络与 HTTP", "question": "HTTPS 的握手过程？为什么需要非对称+对称加密结合？",
     "hint": "证书鉴身份，对称加密传输效率"},
    {"role": "后端", "topic": "系统设计", "question": "如何设计一个短链服务？需要考虑哪些点？",
     "hint": "发号器、哈希冲突、跳转 302/301"},
    {"role": "前端", "topic": "JavaScript 基础", "question": "事件循环里宏任务与微任务的区别？",
     "hint": "Promise 回调是微任务"},
    {"role": "算法", "topic": "复杂度分析", "question": "快速排序的平均与最坏时间复杂度？如何避免最坏？",
     "hint": "随机化 pivot / 三数取中"},
]

try:
    import chromadb

    _HAS_CHROMA = True
except Exception:  # pragma: no cover - 未安装 chromadb 时走内存回退
    _HAS_CHROMA = False

_collection = None


def get_collection():
    """返回 ChromaDB 集合；未安装 chromadb 时返回 None（由 retriever 回退内存）。"""
    global _collection
    if not _HAS_CHROMA:
        return None
    if _collection is None:
        client = chromadb.PersistentClient(path=settings.chroma_path)
        col = client.get_or_create_collection("question_bank")
        if col.count() == 0:
            col.add(
                ids=[str(i) for i in range(len(SEED_BANK))],
                documents=[b["question"] for b in SEED_BANK],
                metadatas=[{"role": b["role"], "topic": b["topic"]} for b in SEED_BANK],
            )
        _collection = col
    return _collection
