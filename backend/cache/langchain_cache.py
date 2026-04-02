"""LangChain SQLite cache setup."""
from langchain.globals import set_llm_cache
from langchain_community.cache import SQLiteCache
from backend.config.settings import LANGCHAIN_CACHE_DB


def init_cache():
    """Initialize SQLite-based LangChain LLM cache.
    
    Why caching?
    - Reduces LLM latency for repeated queries (e.g., same FAQ questions)
    - Saves Ollama inference time for identical prompts
    - Safe to cache: policy FAQs, static rule explanations
    - NOT cached: claim submissions, real-time status queries
    - Expiry: SQLite cache is persistent; manual purge monthly
    """
    set_llm_cache(SQLiteCache(database_path=LANGCHAIN_CACHE_DB))
    print("[Cache] SQLite LLM cache initialized")
