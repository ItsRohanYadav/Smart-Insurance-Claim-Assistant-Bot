"""Summary memory for conversation history compression."""
from langchain.memory import ConversationSummaryMemory
from backend.models.llm import get_llm


def create_summary_memory():
    """Create a summary memory instance."""
    llm = get_llm(temperature=0)
    memory = ConversationSummaryMemory(llm=llm, return_messages=True)
    return memory
