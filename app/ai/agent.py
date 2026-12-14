from langchain.tools import tool
from langchain_core.language_models import BaseLanguageModel
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.runtime import Runtime

from app.db.session import SessionLocal
from app.services.knowledge import get_context
from app.ai.prompts import SYSTEM_PROMPT
from app.repositories.support_tickets import save_ticket

# does it work in RAM
memory_saver = InMemorySaver()


@tool
def get_subscription(user_id: int) -> dict:
    """Gets subscription"""
    # get user info
    return {
        "status": "active",
        "plan": "Pro",
        "billing_id": "1"
    }


@tool
def get_payment_history(billing_id: int) -> dict:
    """Gets payment history"""
    # check billing id in db if not result return account not found
    return [
        {"date": "2026-11-15", "amount": 1250, "currency": "PLN", "status": "proceed"},
        {"date": "2026-11-16", "amount": 1250, "currency": "PLN", "status": "proceed"},
    ]



@tool
def search_base(question: str):
    """Search documents in database via vector search"""
    with SessionLocal() as db:
        return get_context(db, question)


@tool
def create_support_ticket(description: str, runtime: Runtime):
    """Create support ticket"""
    thread_id = runtime.config["configurable"]["thread_id"]

    with SessionLocal().begin() as db:
        ticket = save_ticket(db, thread_id, description)

    return {"ticket_id": ticket_id}



def build_agent(llm: BaseLanguageModel):
    return create_agent(
        model=llm,
        tools=[search_base, get_payment_history, get_subscription],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=memory_saver
    ) 