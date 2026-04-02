"""RAG chain for answering insurance queries."""
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from backend.models.llm import get_llm
from backend.rag.retriever import get_retriever, retrieve_relevant_docs


RAG_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are the LTM Health Insurance Claims Assistant. Use the following context from insurance policy documents to answer the employee's question accurately.

Context from insurance documents:
{context}

Employee Question: {question}

Instructions:
- Answer based strictly on the context provided
- If the answer is not in context, say "I don't have specific information on this. Please contact HR at hr-insurance@ltm.com"
- Be concise, friendly and professional
- If the question is about a specific company policy, mention the company name

Answer:"""
)


def get_rag_chain():
    """Build and return the RAG chain."""
    llm = get_llm(temperature=0.2)
    retriever = get_retriever(k=4)
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": RAG_PROMPT},
        return_source_documents=True,
    )
    return chain


def query_rag(question: str) -> dict:
    """Query the RAG chain and return answer with sources."""
    try:
        chain = get_rag_chain()
        result = chain.invoke({"query": question})
        answer = result.get("result", "")
        sources = [doc.metadata.get("source", "") for doc in result.get("source_documents", [])]
        return {"answer": answer, "sources": list(set(sources))}
    except Exception as e:
        return {"answer": f"RAG query failed: {str(e)}. Please contact HR.", "sources": []}
