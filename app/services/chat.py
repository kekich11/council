from langchain_core.prompts import ChatPromptTemplate
from sqlalchemy.orm import Session

from app.schemas.ask import ChatResponse
from app.ai.prompts import SYSTEM_PROMPT
from app.services.knowledge import get_context


def answer(db: Session, question: str, llm: ChatPromptTemplate) -> ChatResponse:
    context = get_context(db, question, top_k=3)
    
    if not context:
        return ChatResponse(answer="No data in database", source_ids=[], needs_human_support=True)


    
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Context: {context}, question: {question}")
    ])
    # messages = prompt.invoke({"context": context, "question": question})
    # return llm.invoke(messages).text
    llm = llm.with_structured_output(ChatResponse)
    chain = prompt | llm
    return chain.invoke({"context": context, "question": question})


def answer_stream(db: Session, question: str, llm: ChatPromptTemplate) -> ChatResponse:
    context = get_context(db, question, top_k=3)
    
    if not context:
        yield "No data in database"
        return


    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Context: {context}, question: {question}")
    ])
    # messages = prompt.invoke({"context": context, "question": question})
    # return llm.invoke(messages).text
    chain = prompt | llm

    for chunk in chain.stream({"context": context, "question": question}):
        yield chunk.text