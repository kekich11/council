import sys
from app.ai.embedding import embed
from app.config import settings, BASE_DIR
from app.db.session import SessionLocal
from app.repositories.chunks import add_chunks
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def main() -> None:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    chunks = [] 

    if "pdf" in sys.argv:
        documents = PyPDFLoader(BASE_DIR / "data"/ "docs" / "test_document.pdf").load()
        chunks = splitter.split_documents(documents=documents)
        text_chunks = [chunk.page_content for chunk in chunks]
        print("CHUNKS PDF", text_chunks)
        vectors = embed(text_chunks)

        with SessionLocal.begin() as db:
            add_chunks(db, text_chunks, vectors)

        print(f"Indexed: {len(chunks)} chunks")
    elif "md" in sys.argv: 
        paths = sorted((BASE_DIR / "data"/ "docs").glob("*.md"))
        texts = [path.read_text(encoding="utf-8") for path in paths]
        for text in texts:
            chunks.extend(splitter.split_text(text))

        vectors = embed(chunks)

        with SessionLocal.begin() as db:
            add_chunks(db, texts, vectors)

        print(f"Indexed: {len(paths)} documents")
    else:
        print("Not described format")
        return
    

if __name__ == "__main__":
    main()