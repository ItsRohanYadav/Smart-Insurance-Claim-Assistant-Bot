# 🏥 LTM Health Insurance Claim Assistant

> AI-powered multi-turn insurance claim processing chatbot for LTM employees.
> Built with **Mistral + LangChain + RAG + ChromaDB + FastAPI + Streamlit**.

---

## 📋 Overview

LTM employees can use this assistant to:
- 🆕 **File insurance claims** with step-by-step guidance
- 🪪 **Verify policy details** instantly using Employee ID
- 📊 **Track claim status** using Application Number (persisted forever)
- ❓ **Get policy answers** via RAG over insurance documents
- 📎 **Upload hospital bills** (PDF) for auto-extraction

### Supported Insurance Companies
| Prefix | Company | Helpline |
|--------|---------|----------|
| `N-` | NIVABUPA | 1800-209-5858 |
| `S-` | STAR-HEALTH | 1800-425-2255 |
| `C-` | CGTLI | 1800-102-4488 |

---

## 🏗️ Architecture

```
Streamlit UI (Chat + Policy Card + Claim Tracker)
        │
        ▼
FastAPI Backend (/chat /claim /rag /upload /companies)
        │
    ┌───┴─────────────────────────────────┐
    ▼           ▼           ▼             ▼
  LLM         RAG        Memory        Tools
(Mistral)  (ChromaDB) (Entity+Summary  (Policy/Fraud/
           (FAISS)     +Long-term JSON)  Payout/Parser)
```

**Memory Strategy:**
- **Entity Memory** — Tracks employee, policy, claim entities within session
- **Summary Memory** — Compresses long conversation history
- **Long-Term JSON Memory** — Permanently stores all claim application numbers and details; never forgotten across sessions

**Why ChromaDB?** Persistent vector store with metadata filtering, efficient similarity search, and easy local deployment vs FAISS which is in-memory only.

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.ai) installed and running

### 1. Pull Ollama Models
```bash
ollama pull mistral
ollama pull nomic-embed-text
```

### 2. Install Dependencies
```bash
cd ltm-insurance-assistant
pip install -r requirements.txt
```

### 3. Initialize RAG Vector Store
```bash
python -m backend.init_rag
```

### 4. Start FastAPI Backend
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Start Streamlit Frontend
```bash
streamlit run frontend/app.py
```

Access at: **http://localhost:8501**

---

## 📁 Folder Structure

```
ltm-insurance-assistant/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── init_rag.py                # RAG initialization script
│   ├── api/
│   │   ├── chat.py                # /chat endpoint
│   │   ├── claim.py               # /claim endpoints (track, update)
│   │   ├── rag.py                 # /rag/query endpoint
│   │   ├── upload.py              # /upload/bill endpoint
│   │   └── companies.py           # /companies endpoint
│   ├── agents/
│   │   └── master_agent.py        # Core conversational agent
│   ├── tools/
│   │   ├── policy_lookup.py       # Employee & policy lookup tool
│   │   ├── claim_validator.py     # Claim validation tool
│   │   ├── fraud_detection.py     # Fraud risk scoring tool
│   │   ├── payout_calculator.py   # Payout estimation tool
│   │   ├── document_parser.py     # PDF bill parser tool
│   │   └── insurance_companies.py # Company info store
│   ├── rag/
│   │   ├── vector_store.py        # ChromaDB setup & indexing
│   │   ├── retriever.py           # RAG retriever
│   │   └── rag_chain.py           # LangChain RAG chain
│   ├── memory/
│   │   ├── conversation_state.py  # Per-session state manager
│   │   ├── entity_memory.py       # LangChain entity memory
│   │   ├── summary_memory.py      # LangChain summary memory
│   │   └── long_term_memory.py    # Persistent JSON claim store
│   ├── cache/
│   │   ├── langchain_cache.py     # SQLite LLM cache
│   │   └── in_memory_cache.py     # LRU employee cache
│   ├── models/
│   │   ├── llm.py                 # Ollama/Mistral setup
│   │   └── embeddings.py          # nomic-embed-text setup
│   └── config/
│       ├── settings.py            # App settings
│       └── constants.py           # Company constants
├── frontend/
│   └── app.py                     # Streamlit UI (red/white theme)
├── data/
│   ├── employee_db/
│   │   ├── employees.json         # 8 LTM employees with policies
│   │   └── claims.json            # Persistent claims database
│   ├── policies/
│   │   ├── nivabupa_policy.txt
│   │   ├── starhealth_policy.txt
│   │   └── cgtli_policy.txt
│   ├── faqs/insurance_faq.txt
│   ├── claims_rules/claim_guidelines.txt
│   └── fraud_guidelines/fraud_rules.txt
├── evaluation/
│   ├── rag_evaluation.py          # Precision@k, Recall@k, Hit Rate
│   ├── response_quality.py        # ROUGE-L, BLEU
│   └── latency_tests.py           # LLM & retrieval latency
├── tests/
│   └── api_tests.py               # API integration tests
├── vector_db/                     # ChromaDB persisted (auto-created)
├── .env                           # Environment variables
└── requirements.txt
```

---

## 🔧 Tools Implemented

| Tool | Purpose |
|------|---------|
| `policy_lookup.py` | Identify employee, policy company from prefix, validate active status |
| `claim_validator.py` | Validate claim fields, dates, waiting periods, exclusions |
| `fraud_detection.py` | Score claims 0-100 for fraud risk with flag explanations |
| `payout_calculator.py` | Estimate payout after deductions (room rent, co-pay, sum insured cap) |
| `document_parser.py` | Extract text & key fields from hospital bill PDFs |

---

## 💰 Caching Strategy

- **LangChain SQLite Cache** — Caches LLM responses for identical prompts (FAQ answers, policy explanations). Reduces latency by ~60-80% on repeated queries.
- **LRU In-Memory Cache** — Employee database loaded once per process via `@lru_cache`. Avoids repeated JSON file reads.
- **Safe to cache:** Policy FAQs, static document answers, company info
- **NOT cached:** Claim submissions, real-time status queries, fraud assessments
- **Expiry:** SQLite cache purged monthly; in-memory cleared on process restart

---

## 🧪 Running Evaluations

```bash
cd evaluation

# RAG Precision/Recall
python rag_evaluation.py

# Response Quality (BLEU/ROUGE)
python response_quality.py

# Latency Tests
python latency_tests.py
```

---

## 👥 Sample Employees (Test Data)

| Employee ID | Name | Insurance | Policy No |
|-------------|------|-----------|-----------|
| LTM001 | Arjun Mehta | NIVABUPA | N-2024-001234 |
| LTM002 | Sneha Patil | STAR-HEALTH | S-2024-005678 |
| LTM003 | Vikram Desai | CGTLI | C-2024-009012 |
| LTM004 | Priya Krishnan | NIVABUPA | N-2024-003456 |
| LTM005 | Rohit Sharma | STAR-HEALTH | S-2024-007890 |
| LTM006 | Kavita Nair | CGTLI | C-2024-001122 |
| LTM007 | Aditya Kumar | NIVABUPA | N-2024-007788 |
| LTM008 | Meena Iyer | STAR-HEALTH | S-2024-004433 |

---

## 📞 HR Contact

**LTM HR Insurance Help Desk**  
📧 hr-insurance@ltm.com  
📞 080-4001-5000 Ext 2034
