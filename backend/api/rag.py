"""RAG query API endpoint."""
from fastapi import APIRouter
from pydantic import BaseModel
from backend.rag.rag_chain import query_rag
from backend.rag.retriever import retrieve_relevant_docs

router = APIRouter(prefix="/rag", tags=["rag"])


class RAGRequest(BaseModel):
    query: str
    k: int = 4


@router.post("/query")
async def rag_query(req: RAGRequest):
    result = query_rag(req.query)
    return result


@router.post("/retrieve")
async def retrieve_docs(req: RAGRequest):
    docs = retrieve_relevant_docs(req.query, k=req.k)
    return {"query": req.query, "documents": docs}
