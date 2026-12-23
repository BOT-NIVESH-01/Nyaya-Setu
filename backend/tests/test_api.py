import pytest
from fastapi.testclient import TestClient
from backend.app.config import Settings
from backend.app.main import app
from backend.app.api.routes import (
    health_check, get_sources_metadata, handle_search,
    handle_query, get_llm_status
)
from backend.app.models.schemas import QueryRequest, SearchRequest

client = TestClient(app)


def test_health_endpoint():
    resp = health_check()
    assert resp["status"] == "healthy"
    assert resp["service"] == "Legal Evidence AI"
    assert resp["corpus_ready"] is True
    assert resp["statutes_count"] >= 20
    assert "case_law_count" in resp
    assert resp["embedding_model"]
    assert isinstance(resp["groq_configured"], bool)


def test_health_http_and_cors_headers():
    res = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") == "http://localhost:5173"
    body = res.json()
    assert body["corpus_ready"] is True
    assert body["statutes_count"] >= 20

    custom = Settings(ALLOWED_ORIGINS="https://legal.example.com, http://127.0.0.1:5173")
    assert custom.cors_origins == ["https://legal.example.com", "http://127.0.0.1:5173"]


def test_sources_endpoint():
    resp = get_sources_metadata()
    assert resp["total_documents"] >= 20
    assert len(resp["acts"]) >= 4


def test_llm_status_endpoint():
    resp = get_llm_status()
    assert resp.ollama_url
    assert "ollama" in resp.recommended_pull_command


def test_search_endpoint():
    req = SearchRequest(query="punishment for identity theft", top_k=5, mode="hybrid")
    resp = handle_search(req)
    assert resp.total_results > 0
    assert len(resp.results) <= 5


def test_query_endpoint():
    req = QueryRequest(
        query="What provision applies to theft committed on 15 March 2021?",
        query_date="2021-03-15",
        retrieval_mode="proposed"
    )
    resp = handle_query(req)
    assert resp.query_id
    assert len(resp.relevant_provisions) > 0
    assert resp.support_decision in ["SUPPORTED", "PARTIALLY_SUPPORTED", "INSUFFICIENT_EVIDENCE"]
    assert resp.disclaimer


def test_search_case_law_scope():
    req = SearchRequest(query="Supreme Court Armed Forces Tribunal promotion", top_k=5, mode="hybrid", scope="case_law")
    resp = handle_search(req)
    assert resp.total_results > 0
    assert resp.results[0].document.act_code == "SC_CASE_LAW"


def test_verify_endpoint_http():
    payload = {
        "claims": ["Theft carries imprisonment under Indian criminal law."],
        "evidence_texts": [
            "Whoever intends to take dishonestly any moveable property commits theft and may be punished with imprisonment."
        ],
    }
    res = client.post("/api/verify", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert len(body["verified_claims"]) >= 1
    assert "overall_support_score" in body
    assert body["support_decision"] in [
        "SUPPORTED", "PARTIALLY_SUPPORTED", "INSUFFICIENT_EVIDENCE", "CONFLICTING_EVIDENCE"
    ]


def test_chat_endpoint_http():
    payload = {
        "messages": [
            {"role": "user", "content": "What should I do if someone commits online identity theft?"}
        ],
        "top_k": 3,
    }
    res = client.post("/api/chat", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["reply"].strip()
    assert len(body["citations"]) > 0
    assert body["disclaimer"]


@pytest.mark.parametrize(
    "endpoint,payload",
    [
        ("/api/query", {"query": "ab"}),
        ("/api/query", {"query": "   "}),
        ("/api/query", {"query": "theft punishment law", "query_date": "15-03-2024"}),
        ("/api/query", {"query": "theft punishment law", "query_date": "2024-02-31"}),
        ("/api/query", {"query": "theft punishment law", "top_k": 0}),
        ("/api/query", {"query": "theft punishment law", "top_k": 99}),
        ("/api/search", {"query": "x", "top_k": 5}),
        ("/api/search", {"query": "theft", "scope": "invalid_scope"}),
        ("/api/chat", {"messages": []}),
        ("/api/verify", {"claims": [], "evidence_texts": ["Statutory evidence"]}),
    ],
)
def test_api_schema_validation_rejects_invalid_inputs(endpoint, payload):
    res = client.post(endpoint, json=payload)
    assert res.status_code == 422


def test_chat_rejects_short_latest_user_message():
    res = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "hi"}], "top_k": 3},
    )
    assert res.status_code == 422
