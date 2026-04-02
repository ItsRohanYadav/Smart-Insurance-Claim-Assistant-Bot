"""LLM model setup using Ollama/Mistral."""
from langchain_ollama import OllamaLLM
from langchain_community.llms import Ollama
from backend.config.settings import OLLAMA_BASE_URL, LLM_MODEL


def get_llm(temperature: float = 0.3, streaming: bool = False):
    """Get the configured LLM instance."""
    try:
        llm = OllamaLLM(
            model=LLM_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=temperature,
        )
        return llm
    except Exception:
        # Fallback to older import
        llm = Ollama(
            model=LLM_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=temperature,
        )
        return llm
