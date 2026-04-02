"""Vector store setup using ChromaDB for RAG."""
import os
from langchain_chroma import Chroma
from langchain_community.vectorstores import Chroma as ChromaLegacy
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from backend.models.embeddings import get_embeddings
from backend.config.settings import VECTOR_DB_PATH, DATA_DIR


def get_vector_store(persist_directory: str = None):
    """Get or create the ChromaDB vector store."""
    if persist_directory is None:
        persist_directory = VECTOR_DB_PATH
    os.makedirs(persist_directory, exist_ok=True)
    embeddings = get_embeddings()
    try:
        store = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings,
            collection_name="ltm_insurance_kb"
        )
    except Exception:
        store = ChromaLegacy(
            persist_directory=persist_directory,
            embedding_function=embeddings,
            collection_name="ltm_insurance_kb"
        )
    return store


def load_and_index_documents():
    """Load all policy/FAQ documents and index into vector store."""
    docs = []
    data_dirs = [
        os.path.join(DATA_DIR, "policies"),
        os.path.join(DATA_DIR, "faqs"),
        os.path.join(DATA_DIR, "claims_rules"),
        os.path.join(DATA_DIR, "fraud_guidelines"),
    ]
    for d in data_dirs:
        if not os.path.exists(d):
            continue
        for fname in os.listdir(d):
            if fname.endswith(".txt"):
                fpath = os.path.join(d, fname)
                loader = TextLoader(fpath, encoding="utf-8")
                docs.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", "===", "---", ". ", " "],
    )
    chunks = splitter.split_documents(docs)
    print(f"[RAG] Loaded {len(docs)} docs → {len(chunks)} chunks")

    store = get_vector_store()
    store.add_documents(chunks)
    print(f"[RAG] Indexed {len(chunks)} chunks into ChromaDB")
    return store
