from functools import cache
from langchain_openai import ChatOpenAI

from app.config import settings


@cache
def get_llm() -> ChatOpenAI:
    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key
    )
    return llm