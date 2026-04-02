"""FastAPI application entry point for LTM Insurance Claim Assistant."""
import sys
import os
sys.path.insert(0, os.path.abspath("."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api import chat, claim, rag, upload, companies
from backend.cache.langchain_cache import init_cache

init_cache()

app = FastAPI(
    title="LTM Health Insurance Claim Assistant API",
    version="1.0.0",
    description="AI-powered insurance claim processing assistant for LTM employees",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(claim.router)
app.include_router(rag.router)
app.include_router(upload.router)
app.include_router(companies.router)


@app.get("/")
def root():
    return {"message": "LTM Insurance Claim Assistant API v1.0 is running", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "healthy"}
