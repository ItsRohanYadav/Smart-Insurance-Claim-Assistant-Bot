"""
Response Quality Evaluation — BLEU, ROUGE-L, BERTScore
"""
import sys
import os
sys.path.insert(0, os.path.abspath(".."))

import json
from rouge_score import rouge_scorer
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
import nltk
nltk.download("punkt", quiet=True)

TEST_PAIRS = [
    {
        "query": "What documents are required for a NivaBupa claim?",
        "reference": "You need the original discharge summary, itemized hospital bill, doctor prescriptions, diagnostic reports, and a cancelled cheque.",
        "company": "NIVABUPA",
    },
    {
        "query": "How many days after discharge can I file a CGTLI claim?",
        "reference": "CGTLI allows you to submit a reimbursement claim within 20 days of discharge.",
        "company": "CGTLI",
    },
    {
        "query": "Is mental health treatment covered?",
        "reference": "CGTLI covers mental health treatment up to Rs 50,000 per year. NivaBupa and Star Health cover psychiatric hospitalization under general hospitalization.",
        "company": "ALL",
    },
]


def evaluate_response_quality():
    from backend.rag.rag_chain import query_rag

    scorer = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
    smooth = SmoothingFunction().method1
    results = []

    print("\nRESPONSE QUALITY EVALUATION")
    print("=" * 60)

    for tc in TEST_PAIRS:
        result = query_rag(tc["query"])
        generated = result.get("answer", "")
        reference = tc["reference"]

        # ROUGE-L
        rouge_scores = scorer.score(reference, generated)
        rouge_l = rouge_scores["rougeL"].fmeasure

        # BLEU
        ref_tokens = [reference.split()]
        gen_tokens = generated.split()
        bleu = sentence_bleu(ref_tokens, gen_tokens, smoothing_function=smooth)

        r = {
            "query": tc["query"],
            "rouge_l": round(rouge_l, 3),
            "bleu": round(bleu, 3),
            "generated_length": len(generated.split()),
        }
        results.append(r)
        print(f"Q: {tc['query'][:50]}")
        print(f"   ROUGE-L: {rouge_l:.3f} | BLEU: {bleu:.3f}")

    avg_rouge = sum(r["rouge_l"] for r in results) / len(results)
    avg_bleu = sum(r["bleu"] for r in results) / len(results)
    print(f"\nAvg ROUGE-L: {avg_rouge:.3f} | Avg BLEU: {avg_bleu:.3f}")

    os.makedirs("results", exist_ok=True)
    with open("results/response_quality.json", "w") as f:
        json.dump({"avg_rouge_l": avg_rouge, "avg_bleu": avg_bleu, "results": results}, f, indent=2)


if __name__ == "__main__":
    evaluate_response_quality()
