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


def test_vector_engine_disk_cache_hit_and_invalidation(tmp_path, monkeypatch):
    import json
    import os
    import numpy as np
    from backend.app.config import settings
    from backend.app.models.schemas import LegalDocumentChunk
    from backend.app.retrieval.vector_engine import VectorEngine

    monkeypatch.setattr(settings, "EMBEDDING_CACHE_DIR", str(tmp_path))

    docs = [
        LegalDocumentChunk(
            document_id="CACHE_DOC_1",
            act_name="Indian Penal Code, 1860",
            act_code="IPC",
            section="378",
            title="Theft",
            text="Whoever intending to take dishonestly any moveable property commits theft.",
            source="India Code",
            source_url="https://indiacode.nic.in",
            version="1860",
        ),
        LegalDocumentChunk(
            document_id="CACHE_DOC_2",
            act_name="Bharatiya Nyaya Sanhita, 2023",
            act_code="BNS",
            section="303",
            title="Theft",
            text="Theft punishment and community service for petty theft under BNS.",
            source="India Code",
            source_url="https://indiacode.nic.in",
            version="2023",
        ),
    ]

    v1 = VectorEngine(docs, cache_name="unit_test_cache")
    npy_path = os.path.join(str(tmp_path), "unit_test_cache_embeddings.npy")
    meta_path = os.path.join(str(tmp_path), "unit_test_cache_meta.json")
    assert os.path.exists(npy_path)
    assert os.path.exists(meta_path)
    with open(meta_path, "r", encoding="utf-8") as f:
        meta1 = json.load(f)

    # Re-instantiate with identical docs -> should hit cache (same fingerprint)
    v2 = VectorEngine(docs, cache_name="unit_test_cache")
    assert np.allclose(v1.embeddings, v2.embeddings)

    # Modify text -> should invalidate cache and update fingerprint
    docs[1] = docs[1].model_copy(update={"text": "Updated statutory wording for repeat theft conviction."})
    v3 = VectorEngine(docs, cache_name="unit_test_cache")
    with open(meta_path, "r", encoding="utf-8") as f:
        meta3 = json.load(f)
    assert meta3["fingerprint"] != meta1["fingerprint"]
    assert not np.allclose(v1.embeddings[1], v3.embeddings[1])


def test_statutory_crosswalk_expansion(pipeline):
    from backend.app.utils.text_cleaner import expand_statutory_crosswalk

    expanded = expand_statutory_crosswalk("What replaced Section 420 IPC?")
    assert "BNS Section 318" in expanded

    results = pipeline.fusion_engine.search("What is the modern equivalent of Section 420 IPC?", top_k=25)
    act_sections = {(r.document.act_code, r.document.section) for r in results}
    assert ("BNS", "318") in act_sections or ("IPC", "420") in act_sections
