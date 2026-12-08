from functools import cache
from langchain_openai import ChatOpenAI
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from app.config import settings


@cache
def get_llm() -> BaseChatModel:
    llm = init_chat_model(
        model=settings.chat_model,
        api_key=settings.chat_model_api_key
    )
    return llm