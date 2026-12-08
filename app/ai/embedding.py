from openai import OpenAI
from app.config import settings


def embed(text: list[str]) -> list[list[float]]:
    client = OpenAI(api_key=settings.chat_model_api_key)
    response = client.embeddings.create(
        model=settings.embedding_model,
        dimensions=settings.embedding_dimensions,
        input=text
    )

    return [embedding.embedding for embedding in response.data]

