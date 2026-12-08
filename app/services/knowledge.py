from app.ai.embedding import embed
from sqlalchemy.orm import Session
from app.repositories.chunks import search_chunks


def get_context(db:Session, question: str, top_k: int = 3):
    return [
        {"id": id, "content": content}
        for id, content, _ in search(db, question, top_k)
    ]

def search(db: Session, question:str, top_k: int = 3):
    vector = embed([question])[0]
    return search_chunks(db, vector, top_k)