"""
Latency Tests — LLM response time, Retrieval time, End-to-end latency
"""
import sys, os, time, statistics, json
sys.path.insert(0, os.path.abspath(".."))

QUERIES = [
    "What documents are needed for a claim?",
    "Is my surgery covered?",
    "What is the waiting period for pre-existing conditions?",
    "How do I file a cashless claim?",
    "What are the exclusions under NivaBupa?",
]


def measure_retrieval_latency(n_runs: int = 5):
    from backend.rag.retriever import retrieve_relevant_docs
    times = []
    for q in QUERIES[:n_runs]:
        start = time.time()
        retrieve_relevant_docs(q, k=4)
        times.append((time.time() - start) * 1000)
    return {"avg_ms": round(statistics.mean(times), 1), "max_ms": round(max(times), 1), "min_ms": round(min(times), 1)}


def measure_rag_chain_latency(n_runs: int = 3):
    from backend.rag.rag_chain import query_rag
    times = []
    for q in QUERIES[:n_runs]:
        start = time.time()
        query_rag(q)
        times.append((time.time() - start) * 1000)
    return {"avg_ms": round(statistics.mean(times), 1), "max_ms": round(max(times), 1), "min_ms": round(min(times), 1)}


if __name__ == "__main__":
    print("\nLATENCY TESTS")
    print("=" * 50)
    print("\n[1] Retrieval Latency (ChromaDB)")
    r = measure_retrieval_latency()
    print(f"  Avg: {r['avg_ms']}ms | Min: {r['min_ms']}ms | Max: {r['max_ms']}ms")

    print("\n[2] RAG Chain (Retrieval + LLM)")
    r2 = measure_rag_chain_latency()
    print(f"  Avg: {r2['avg_ms']}ms | Min: {r2['min_ms']}ms | Max: {r2['max_ms']}ms")

    os.makedirs("results", exist_ok=True)
    with open("results/latency_results.json", "w") as f:
        json.dump({"retrieval": r, "rag_chain": r2}, f, indent=2)
    print("\nResults saved to results/latency_results.json")
