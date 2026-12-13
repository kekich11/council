from app.repositories.chunks import search_chunks
from app.ai.prompts import SYSTEM_PROMPT
from langchain_core.prompts import ChatPromptTemplate
from app.services.knowledge import get_context
from sqlalchemy.orm import Session



def answer(db: Session, question: str, llm: ChatPromptTemplate):
    context = get_context(db, question, top_k=3)
    
    if not context:
        return "No data in database"
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Context: {context}, question: {question}")
    ])
    # messages = prompt.invoke({"context": context, "question": question})
    # return llm.invoke(messages).text
    chain = prompt | llm
    return chain.invoke({"context": context, "question": question}).text
