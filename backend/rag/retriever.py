"""RAG retriever pipeline."""
from backend.rag.vector_store import get_vector_store


def get_retriever(k: int = 4):
    """Get the retriever from the vector store."""
    store = get_vector_store()
    return store.as_retriever(search_kwargs={"k": k})


def retrieve_relevant_docs(query: str, k: int = 4) -> list:
    """Retrieve top-k relevant document chunks for a query."""
    retriever = get_retriever(k=k)
    docs = retriever.invoke(query)
    return [{"content": d.page_content, "source": d.metadata.get("source", "unknown")} for d in docs]
