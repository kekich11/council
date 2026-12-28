from openai import OpenAI
from app.config import settings
from langfuse import observe 
from functools import cache
from langchain.embeddings import init_embeddings


@cache 
def get_embeddings():
    return init_embeddings(
        settings.embedding_model,
        api_key=settings.chat_model_api_key,
        dimensions=settings.embedding_dimensions
    )

@observe
def embed(text: list[str]) -> list[list[float]]:
    #embeddings = get_embeddings

    client = OpenAI(api_key=settings.chat_model_api_key)
    response = client.embeddings.create(
        model=settings.embedding_model,
        dimensions=settings.embedding_dimensions,
        input=text
    )

    return [embedding.embedding for embedding in response.data]

