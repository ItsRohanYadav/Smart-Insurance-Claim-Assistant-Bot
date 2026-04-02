"""Entity memory for tracking session-level entities (employee, policy, claim)."""
from langchain.memory import ConversationEntityMemory
from backend.models.llm import get_llm


def create_entity_memory():
    """Create an entity memory instance."""
    llm = get_llm(temperature=0)
    memory = ConversationEntityMemory(llm=llm, return_messages=True)
    return memory
