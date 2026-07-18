"""LLM 客户端封装。

- mock 模式：无需 API key，返回确定性占位结果，便于本地零配置跑通流程与演示。
- api 模式：OpenAI 兼容接口（可接 deepseek / 硅基流动 / 本地 vllm 等）。
"""
import json
import re

from app.config import settings


class LLMClient:
    def __init__(self):
        self.mode = settings.llm_mode
        self._client = None
        if self.mode == "api":
            from openai import OpenAI

            self._client = OpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)

    async def complete(self, prompt: str, system: str | None = None, json_mode: bool = False) -> str:
        """返回模型文本输出。json_mode=True 时调用方期望拿到可 json.loads 的字符串。"""
        if self.mode == "mock":
            return self._mock(prompt, json_mode)
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        resp = self._client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""

    # ---- mock 实现：根据 prompt 关键词给合理占位，方便无 key 联调 ----
    def _mock(self, prompt: str, json_mode: bool) -> str:
        p = prompt.lower()
        if json_mode and ("score" in p or "打分" in p):
            return json.dumps(
                {"score": 7, "reason": "（mock）回答结构完整，覆盖了关键点。", "missing": ["可补充复杂度分析"]},
                ensure_ascii=False,
            )
        if json_mode and ("简历" in p or "resume" in p or "技能" in p or "skill" in p):
            return json.dumps(
                {
                    "name": "张三",
                    "skills": ["Python", "FastAPI", "MySQL", "Redis"],
                    "projects": [
                        {"name": "二手书交易平台", "description": "用 FastAPI+MySQL 实现用户、商品、订单模块"}
                    ],
                    "education": "某大学 软件工程 本科",
                    "experience_years": 0.5,
                    "summary": "（mock）熟悉 Python 后端，做过课程项目。",
                },
                ensure_ascii=False,
            )
        if "面试官" in prompt or "出题" in prompt or "question" in p:
            return "（mock）请简述你在该项目中遇到的最大技术挑战，以及你是如何解决的？"
        if "报告" in prompt or "report" in p or "总结" in prompt:
            return "（mock）候选人整体表现良好，建议在算法复杂度与系统设计表达上加强。"
        return "（mock）已收到。"


def extract_json(text: str) -> dict:
    """从模型输出中稳健地抽取 JSON（容忍 markdown 代码块包裹）。"""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise
