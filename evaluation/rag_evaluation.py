"""
RAG Evaluation Script - LTM Insurance Claim Assistant
Measures: Precision@k, Recall@k, Top-k Hit Rate, Failure Cases
"""
import sys
import os
sys.path.insert(0, os.path.abspath(".."))

import json
import time
from backend.rag.retriever import retrieve_relevant_docs

# Ground truth test cases
TEST_CASES = [
    {
        "query": "What documents are needed for NIVABUPA claim?",
        "expected_keywords": ["discharge summary", "claim form", "cancelled cheque", "prescription"],
        "relevant_company": "NIVABUPA",
    },
    {
        "query": "How long is the waiting period for pre-existing conditions in Star Health?",
        "expected_keywords": ["4 years", "star health", "pre-existing"],
        "relevant_company": "STAR-HEALTH",
    },
    {
        "query": "What is CGTLI mental health coverage?",
        "expected_keywords": ["50,000", "psychiatric", "mental health", "cgtli"],
        "relevant_company": "CGTLI",
    },
    {
        "query": "Is cosmetic surgery covered?",
        "expected_keywords": ["exclusion", "cosmetic", "not covered"],
        "relevant_company": "ALL",
    },
    {
        "query": "What is cashless hospitalization process?",
        "expected_keywords": ["network hospital", "pre-authorization", "helpline"],
        "relevant_company": "ALL",
    },
    {
        "query": "How to file reimbursement claim?",
        "expected_keywords": ["15 days", "discharge", "submit", "original"],
        "relevant_company": "ALL",
    },
]


def hits_at_k(retrieved_docs: list, expected_keywords: list, k: int) -> bool:
    top_k = retrieved_docs[:k]
    combined_text = " ".join([d.get("content", "").lower() for d in top_k])
    return any(kw.lower() in combined_text for kw in expected_keywords)


def precision_at_k(retrieved_docs: list, expected_keywords: list, k: int) -> float:
    top_k = retrieved_docs[:k]
    relevant_count = sum(
        1 for d in top_k
        if any(kw.lower() in d.get("content", "").lower() for kw in expected_keywords)
    )
    return relevant_count / k if k > 0 else 0.0


def run_rag_evaluation(k: int = 4):
    print(f"\n{'='*60}")
    print(f"RAG EVALUATION — LTM Insurance Claim Assistant")
    print(f"k={k}, Test cases={len(TEST_CASES)}")
    print('='*60)

    results = []
    hit_rates = []
    precisions = []

    for i, tc in enumerate(TEST_CASES):
        query = tc["query"]
        expected = tc["expected_keywords"]

        start = time.time()
        docs = retrieve_relevant_docs(query, k=k)
        elapsed = time.time() - start

        hit = hits_at_k(docs, expected, k)
        prec = precision_at_k(docs, expected, k)

        hit_rates.append(hit)
        precisions.append(prec)

        result = {
            "test_case": i + 1,
            "query": query,
            "hit@k": hit,
            "precision@k": round(prec, 3),
            "retrieval_time_ms": round(elapsed * 1000, 1),
            "num_docs_retrieved": len(docs),
        }
        results.append(result)
        status = "✅ HIT" if hit else "❌ MISS"
        print(f"[{i+1}] {status} | P@{k}={prec:.2f} | {elapsed*1000:.0f}ms | {query[:50]}")

    print(f"\n{'─'*60}")
    print(f"Top-{k} Hit Rate:    {sum(hit_rates)/len(hit_rates)*100:.1f}%")
    print(f"Avg Precision@{k}:  {sum(precisions)/len(precisions):.3f}")
    print(f"{'─'*60}\n")

    # Failure cases
    failures = [r for r in results if not r["hit@k"]]
    if failures:
        print("FAILURE CASES:")
        for f in failures:
            print(f"  Query: {f['query']}")

    # Save results
    os.makedirs("results", exist_ok=True)
    with open("results/rag_eval_results.json", "w") as f:
        json.dump({
            "summary": {
                "hit_rate_pct": round(sum(hit_rates)/len(hit_rates)*100, 1),
                "avg_precision": round(sum(precisions)/len(precisions), 3),
                "k": k,
            },
            "results": results,
        }, f, indent=2)
    print("Results saved to results/rag_eval_results.json")
    return results


if __name__ == "__main__":
    run_rag_evaluation(k=4)
