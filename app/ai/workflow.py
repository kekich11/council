from typing import TypedDict, NotRequired, Literal
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langchain_core.language_models import BaseChatModel
from app.ai.prompts import CLASSIFY_PROMPT, NO_ANSWER, ANSWER_AGENT_PROMPT
from sqlalchemy.orm import Session
from app.services.knowledge import get_context
from app.services.billing import read_subscription, read_payment_history


Category = Literal["knowledge", "billing"]


class WorkflowState(TypedDict):
    question: str
    category: NotRequired[Category]
    context: NotRequired[dict]
    answer: NotRequired[str]


class RequestCategory(BaseModel):
    category: Category


def build_workflow(db: Session, llm: BaseChatModel):
    def classifier(state: WorkflowState) -> RequestCategory:
        structured_llm = llm.with_structured_output(RequestCategory)
        result: RequestCategory = structured_llm.invoke([
            ("system", CLASSIFY_PROMPT),
            ("human", state["question"])
        ])
        print("Classifier -> ", result.category)
        return {"category": result.category}

    def search_knowledge(state: WorkflowState):
        return {"context": get_context(db, state["question"])}

    def get_billing_info(_: WorkflowState):
        subscription = read_subscription()
        billing_id = subscription.pop("billing_id")
        payments = read_payment_history(billing_id)
        
        return {"context": {"subscription": subscription, "payments": payments}}


    def generate_answer(state: WorkflowState):
        context = state["context"]
        if not context:
            return NO_ANSWER

        result = llm.invoke([
            ("system", ANSWER_AGENT_PROMPT),
            ("human", f"Context: {context}. Question: {state['question']}")
        ])

        return {"answer": result.text}


    graph = StateGraph(WorkflowState)
    graph.add_node("classifier", classifier)
    graph.add_node("search_knowledge", search_knowledge)
    graph.add_node("get_billing_info", get_billing_info)
    graph.add_node("generate_answer", generate_answer)

    graph.add_edge(START, "classifier")
    graph.add_conditional_edges("classifier", lambda state: state["category"],
        {
            "knowledge": "search_knowledge",
            "billing": "get_billing_info"
        }                              
    )

    # human in the loop
    # interrupt -> command 

    graph.add_edge("search_knowledge", "generate_answer")
    graph.add_edge("get_billing_info", "generate_answer")
    graph.add_edge("generate_answer", END)

    return graph.compile()