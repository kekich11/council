from fastapi import APIRouter, Depends
from langchain_openai import ChatOpenAI
from typing import Annotated

from app.schemas.ask import ChatRequest, ChatResponse
from app.ai.llm import get_llm
from main import answer

router = APIRouter()

@router.post("/ask")
def ask(
    payload: ChatRequest,
    llm: Annotated[ChatOpenAI, Depends(get_llm)]
) -> ChatResponse:
    return ChatResponse(answer=answer(payload.question, llm))