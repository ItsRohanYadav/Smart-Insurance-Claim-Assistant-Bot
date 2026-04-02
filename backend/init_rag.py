"""Initialize the RAG vector store by indexing all policy documents."""
import sys
import os
sys.path.insert(0, os.path.abspath("."))

from backend.rag.vector_store import load_and_index_documents

if __name__ == "__main__":
    print("[Init] Starting RAG document indexing...")
    store = load_and_index_documents()
    print("[Init] RAG initialization complete!")
