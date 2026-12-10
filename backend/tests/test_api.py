import pytest
from backend.app.api.routes import (
    health_check, get_sources_metadata, handle_search,
    handle_query, get_llm_status
)
from backend.app.models.schemas import QueryRequest, SearchRequest

def test_health_endpoint():
    resp = health_check()
    assert resp["status"] == "healthy"
    assert resp["service"] == "Legal Evidence AI"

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
