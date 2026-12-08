import os
import psycopg
import sys

from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain.tools import tool

from pathlib import Path
from pgvector import Vector
from pgvector.psycopg import register_vector 







@tool
def search_base(question: str):
    """
    Search additional context based form customer question
    """
    return get_context(question)






def main():
    if "index" in sys.argv:
        index_documents()
        print("Document indexed")
        return

    llm = ChatOpenAI(
        model=OPENAI_API_MODEL,
        api_key=OPENAI_API_KEY
    )
    if "agent" in sys.argv:
        """ReAct: Though -> Action -> Observation (repat if need) -> answer """
        agent = create_agent(
            model=llm,
            system_prompt=SYSTEM_PROMPT + "Before answer use search_base",
            tools=[search_base]
        )

    while True:
        question = input("Ask question: ") 
        
        if "search" in sys.argv:
            for id, content, distance in search(question=question):
                print(f"ID: {id} | Distance: {distance:.4f}")
                print(content)
                print("---------------")

        elif "agent" in sys.argv:
            result = agent.invoke({"messages": [
                {"role": "user", "content": question}
            ]})
            print(result["messages"][-1].text)
        
        else:
            print(answer(question, llm))