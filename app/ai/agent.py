from langchain.tools import tool, ToolRuntime
from langchain_core.language_models import BaseLanguageModel
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.structured_output import ToolStrategy


from app.db.session import SessionLocal
from app.services.knowledge import get_context
from app.services.billing import read_payment_history, read_subscription
from app.ai.prompts import AGENT_SYSTEM_PROMPT
from app.repositories.support_tickets import save_ticket
from app.schemas.ask import AgentResponse

# does it work in RAM
memory_saver = InMemorySaver()

@tool
def get_subscription() -> dict:
    """Gets subscription plan"""
    return read_subscription()


@tool
def get_payment_history(billing_id: int) -> dict:
    """Gets payment history"""
    return read_payment_history(billing_id)


@tool
def search_base(question: str):
    """Search documents in database via vector search"""
    with SessionLocal() as db:
        return get_context(db, question)


@tool
def create_support_ticket(description: str, runtime: ToolRuntime):
    """Creates a support ticket describing the user's issue.

    Use this tool when the user explicitly asks to contact support,
    report an issue, open a ticket, or escalate a problem.

    Args:
        description: A concise description of the user's problem.
    """
    thread_id = runtime.config["configurable"]["thread_id"]

    with SessionLocal.begin() as db:
        ticket_id = save_ticket(db, thread_id, description)

    return {"ticket_id": ticket_id}



def build_agent(llm: BaseLanguageModel):
    return create_agent(
        model=llm,
        tools=[search_base, get_payment_history, get_subscription, create_support_ticket],
        system_prompt=AGENT_SYSTEM_PROMPT,
        checkpointer=memory_saver,
        response_format=ToolStrategy(AgentResponse)
    ) 

