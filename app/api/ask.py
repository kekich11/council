from fastapi import APIRouter, Depends
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langchain_core.language_models import BaseChatModel
from typing import Annotated
from sqlalchemy.orm import Session
from langfuse.langchain import CallbackHandler

from app.ai.llm import get_llm
from app.ai.agent import build_agent
from app.db.session import get_db
from app.services.chat import answer, answer_stream
from app.schemas.ask import ChatRequest, ChatResponse, AgentRequest, AgentResponse, WorkflowResponse
from app.ai.workflow import build_workflow
from app.ai.langfuse_service import langfuse_handler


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
            },
            "callbacks": [langfuse_handler]
        }
    )
    for message in result["messages"]:
        message.pretty_print() 

    return result["structured_response"]


@router.post("/workflow")
def ask_agent_graph(
    payload: AgentRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)], 
    db: Annotated[Session, Depends(get_db)],
) -> WorkflowResponse:
    workflow = build_workflow(db, llm)
    print(workflow.get_graph().draw_mermaid())
    result = workflow.invoke({"question": payload.question})
    return WorkflowResponse(answer=result["answer"], category=result["category"])



@router.post("/ask_stream", response_class=EventSourceResponse)
def ask_stream(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)], 
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:
    
    response = answer_stream(db, payload.question, llm)

    for text in response:
        yield ServerSentEvent(raw_data=text)

    yield ServerSentEvent(event="done", data="done")