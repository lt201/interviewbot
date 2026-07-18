import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    # LLM：mock 模式可零配置本地运行；api 模式走 OpenAI 兼容接口
    llm_mode: str = os.getenv("LLM_MODE", "mock")  # 'mock' | 'api'
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-3.5-turbo")

    # 面试控制
    max_rounds: int = int(os.getenv("MAX_ROUNDS", "5"))

    # 向量库
    chroma_path: str = os.getenv("CHROMA_PATH", "./data/chroma")


settings = Settings()
