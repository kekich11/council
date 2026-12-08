from app.ai.embedding import embed
from app.config import settings, BASE_DIR
from app.db.session import SessionLocal
from app.repositories.chunks import add_chunks


def main() -> None:
    paths = sorted((BASE_DIR / "data"/ "docs").glob("*.md"))
    texts = [path.read_text(encoding="utf-8") for path in paths]
    vectors = embed(texts)

    with SessionLocal.begin() as db:
        add_chunks(db, texts, vectors)

    print(f"Indexed: {len(paths)} documents")


if __name__ == "__main__":
    main()