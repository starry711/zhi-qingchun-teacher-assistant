import os
from langchain_openai import ChatOpenAI


def get_model_provider() -> str:
    return os.getenv("MODEL_PROVIDER", "deepseek").strip().lower()


def get_chat_model(streaming: bool = False, temperature: float = 0.7):
    provider = get_model_provider()

    if provider == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise ValueError("未找到 DEEPSEEK_API_KEY，请检查 .env 文件")
        return ChatOpenAI(
            model=os.getenv("DEEPSEEK_MODEL_NAME", "deepseek-chat"),
            api_key=api_key,
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            temperature=temperature,
            streaming=streaming,
        )

    if provider == "dashscope":
        from langchain_community.chat_models.tongyi import ChatTongyi

        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise ValueError("未找到 DASHSCOPE_API_KEY，请检查 .env 文件")
        return ChatTongyi(
            model=os.getenv("ALI_MODEL_NAME", "qwen-plus"),
            api_key=api_key,
            temperature=temperature,
            streaming=streaming,
        )

    raise ValueError(f"不支持的 MODEL_PROVIDER: {provider}")
