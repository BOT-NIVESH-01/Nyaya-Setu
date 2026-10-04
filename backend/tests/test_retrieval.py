import pytest
from backend.app.services.pipeline import LegalEvidencePipeline

@pytest.fixture(scope="module")
def pipeline():
    return LegalEvidencePipeline.get_instance()

def test_bm25_exact_term_search(pipeline):
    results = pipeline.bm25_engine.search("theft moveable property", top_k=5)
    assert len(results) > 0
    top_doc, score = results[0]
    assert "theft" in top_doc.title.lower() or "theft" in top_doc.text.lower()
    assert score > 0.0

def test_vector_semantic_search(pipeline):
    results = pipeline.vector_engine.search("punishment for cyber identity fraud and computer cheating", top_k=5)
    assert len(results) > 0
    top_doc, score = results[0]
    assert top_doc.act_code == "IT_ACT"
    assert score > 0.3

def test_hybrid_fusion(pipeline):
    results = pipeline.fusion_engine.search("direction for grant of anticipatory bail", top_k=5)
    assert len(results) > 0
    top_ev = results[0]
    assert top_ev.hybrid_score > 0.0
    sections = [e.document.section for e in results]
    assert "438" in sections or "482" in sections

def test_reranker(pipeline):
    candidates = pipeline.fusion_engine.search("cheating by personation computer resource", top_k=10)
    reranked = pipeline.reranker.rerank("cheating by personation computer resource", candidates, top_k=3)
    assert len(reranked) > 0
    assert reranked[0].rerank_score is not None
    assert reranked[0].document.section in ["66D", "66C", "66"]
