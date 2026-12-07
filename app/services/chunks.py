def get_context(question: str):
    chunks = search(question)
    return [{"id": id, "content": content} for id, content, _ in chunks]