"""Embeddings model setup."""
from langchain_ollama import OllamaEmbeddings
from backend.config.settings import OLLAMA_BASE_URL, EMBEDDING_MODEL


def get_embeddings():
    """Get the configured embeddings model."""
    return OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL,
    )
