import pytest
import json
import os
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk, LegalStatus

def test_legal_corpus_integrity():
    assert os.path.exists(settings.PROCESSED_DATA_PATH)
    with open(settings.PROCESSED_DATA_PATH, "r", encoding="utf-8") as f:
        corpus = json.load(f)
    assert len(corpus) >= 20
    for item in corpus:
        doc = LegalDocumentChunk(**item)
        assert doc.document_id
        assert doc.act_name
        assert doc.section
        assert doc.text
        assert doc.source
        assert doc.version
        assert doc.status in [LegalStatus.IN_FORCE, LegalStatus.SUPERSEDED, LegalStatus.REPEALED, LegalStatus.AMENDED]

def test_evaluation_dataset_integrity():
    assert os.path.exists(settings.EVALUATION_DATA_PATH)
    with open(settings.EVALUATION_DATA_PATH, "r", encoding="utf-8") as f:
        eval_data = json.load(f)
    assert len(eval_data) == 10
    categories = set(item["category"] for item in eval_data)
    assert "CURRENT" in categories
    assert "HISTORICAL" in categories
    assert "MULTI_SECTION" in categories
    assert "ADVERSARIAL" in categories
    assert "UNANSWERABLE" in categories

def test_case_law_corpus_integrity():
    assert os.path.exists(settings.CASE_LAW_DATA_PATH)
    with open(settings.CASE_LAW_DATA_PATH, "r", encoding="utf-8") as f:
        cases = json.load(f)
    assert len(cases) >= 10000
    for item in cases[:100]:
        doc = LegalDocumentChunk(**item)
        assert doc.act_code == "SC_CASE_LAW"
        assert doc.document_id.startswith("SC_CASE_")
        assert doc.text
