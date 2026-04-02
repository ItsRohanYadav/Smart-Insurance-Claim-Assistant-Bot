"""
API Integration Tests for LTM Insurance Claim Assistant
Tests: /chat, /claim/track, /rag/query, /companies, /upload
"""
import sys, os
sys.path.insert(0, os.path.abspath(".."))

import requests
import json

BASE = "http://127.0.0.1:8000"
SESSION = "test-session-001"

def test_health():
    r = requests.get(f"{BASE}/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"
    print("✅ Health check passed")

def test_chat_greeting():
    r = requests.post(f"{BASE}/chat", json={"session_id": SESSION, "message": "Hello"})
    assert r.status_code == 200
    data = r.json()
    assert "response" in data
    assert "stage" in data
    print(f"✅ Chat greeting: stage={data['stage']}")

def test_employee_lookup():
    r = requests.post(f"{BASE}/chat", json={"session_id": SESSION, "message": "My employee ID is LTM001"})
    assert r.status_code == 200
    data = r.json()
    assert data.get("show_policy_card") == True or "Arjun" in data.get("response", "")
    print(f"✅ Employee lookup: show_policy_card={data.get('show_policy_card')}")

def test_rag_query():
    r = requests.post(f"{BASE}/rag/query", json={"query": "What are NIVABUPA exclusions?"})
    assert r.status_code == 200
    data = r.json()
    assert "answer" in data
    print(f"✅ RAG query: answer length={len(data['answer'])}")

def test_companies():
    r = requests.get(f"{BASE}/companies/")
    assert r.status_code == 200
    companies = r.json()
    assert "NIVABUPA" in companies
    assert "STAR-HEALTH" in companies
    assert "CGTLI" in companies
    print(f"✅ Companies endpoint: {list(companies.keys())}")

def test_claim_track_not_found():
    r = requests.get(f"{BASE}/claim/track/LTM-CLM-000000-0000")
    assert r.status_code == 404
    print("✅ Claim track 404 handled correctly")

def test_error_handling_empty_message():
    r = requests.post(f"{BASE}/chat", json={"session_id": SESSION, "message": ""})
    # Should handle gracefully (200 or 422)
    assert r.status_code in [200, 422]
    print("✅ Empty message handled")

if __name__ == "__main__":
    print("\nLTM INSURANCE — API INTEGRATION TESTS")
    print("=" * 50)
    try:
        test_health()
        test_chat_greeting()
        test_employee_lookup()
        test_rag_query()
        test_companies()
        test_claim_track_not_found()
        test_error_handling_empty_message()
        print("\n✅ All tests passed!")
    except AssertionError as e:
        print(f"❌ Test failed: {e}")
    except requests.ConnectionError:
        print("❌ Cannot connect to backend. Run: uvicorn backend.main:app --reload")
