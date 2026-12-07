from app.db.models import Chunk
from sqlalchemy.orm import Session
from sqlalchemy import select


def search(db: Session, vector: list[float], top_k: int = 3):
    distance = Chunk.embedding.cosine_distance(vector)
    stmt = select(Chunk.id, Chunk.content, distance).order_by(distance).limit(top_k)
    return db.execute(stmt).all()

def add_chunks(db: Session, texts: list[str], vector: list[float]):
    pass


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



