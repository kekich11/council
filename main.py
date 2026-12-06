import os
import sys
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import psycopg
from pgvector.psycopg import register_vector 
from pgvector import Vector

load_dotenv()


client = OpenAI(api_key=os.environ['OPENAI_API_KEY'])

BASE_DIR = Path(__file__).resolve().parent
EMBEDDING_MODEL = 'text-embedding-3-small'
EMBEDDING_DIMENSION = 512
DATABASE_URL = os.environ["DATABASE_URL"]
DATA_DOCS_FILES = (BASE_DIR / "data" / "docs").glob("*")

def embed(text: list[str]) -> list[list[float]]:
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        dimensions=EMBEDDING_DIMENSION,
        input=text
    )

    vector = response.data[0].embedding
    print(vector)

    return [embedding.embedding for embedding in response.data]


def index_documents():
    path_texts = [path.read_text() for path in DATA_DOCS_FILES]

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS chunks (
                id SERIAL PRIMARY KEY,
                content TEXT NOT NULL,
                embedding vector ({EMBEDDING_DIMENSION})
            )
        """)
        register_vector(conn)

        vectors = embed(text=path_texts)

        for text, vector in zip(path_texts, vectors):
            conn.execute("""
                INSERT INTO chunks (content, embedding)
                VALUES (%s, %s)
            """, (text, Vector(vector)))


def search(question: str, top_k: int = 3):
    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        question_vector = Vector(embed([question])[0]) 
        return conn.execute(
            """
            SELECT id, content, embedding <=> %s AS distance
            FROM chunks
            ORDER BY distance
            LIMIT %s
            """, (question_vector, top_k)
        ).fetchall()


def main():
    if "index" in sys.argv:
        index_documents()
        print("Document indexed")
        return

    while True:
        question = input("Ask question: ") 

        for id, content, distance in search(question=question):
            print(f"ID: {id} | Distance: {distance:.4f}")
            print(content)
            print("---------------")



if __name__ == "__main__":
    main()
