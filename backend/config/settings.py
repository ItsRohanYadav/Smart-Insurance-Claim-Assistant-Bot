"""Application settings and configuration."""
import os

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "mistral")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

VECTOR_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "vector_db")
LANGCHAIN_CACHE_DB = ".langchain_cache.db"

API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
EMPLOYEE_DB_PATH = os.path.join(DATA_DIR, "employee_db", "employees.json")
CLAIMS_DB_PATH = os.path.join(DATA_DIR, "employee_db", "claims.json")
