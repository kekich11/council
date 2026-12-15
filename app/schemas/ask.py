from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str


class AgentRequest(BaseModel):
    question: str
    thread_id: int


class ChatResponse(BaseModel):
    answer: str
    source_ids: list[int] = Field(description="Id retrieved documents")
    needs_human_support: bool = Field(description="In case it needs human support")


class AgentResponse(BaseModel):
    answer: str
    ticket_id: int | None