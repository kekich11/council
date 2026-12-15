from fastapi import APIRouter, Depends
from langchain_core.language_models import BaseChatModel
from typing import Annotated
from sqlalchemy.orm import Session

from app.ai.llm import get_llm
from app.ai.agent import build_agent
from app.db.session import get_db
from app.services.chat import answer
from app.schemas.ask import ChatRequest, ChatResponse, AgentRequest, AgentResponse


router = APIRouter()

@router.post("/ask")
def ask(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)], 
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:
    
    response = answer(db, payload.question, llm)
    if response.needs_human_support:
        print("Some functionality, send SMS")

    return response
    


@router.post("/agent")
def ask_agent(
    payload: AgentRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)], 
) -> AgentResponse:
    agent = build_agent(llm)

    result = agent.invoke(
        {"messages": [("human", payload.question)]},
        config={
            "configurable": {
                "thread_id": payload.thread_id
            }
        }
    )
    for message in result["messages"]:
        message.pretty_print() 

    return result["structured_response"]