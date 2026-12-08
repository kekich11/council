from fastapi import APIRouter, Depends
from langchain_core.language_models import BaseChatModel
from typing import Annotated
from sqlalchemy.orm import Session

from app.ai.llm import get_llm
from app.db.session import get_db
from app.services.chat import answer
from app.schemas.ask import ChatRequest, ChatResponse


router = APIRouter()

@router.post("/ask")
def ask(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)], 
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:
    return ChatResponse(answer=answer(db, payload.question, llm))