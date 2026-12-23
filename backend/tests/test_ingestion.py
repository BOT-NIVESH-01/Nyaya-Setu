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
    assert len(eval_data) == 20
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


def test_public_act_noise_stripping_and_stub_filtering():
    from backend.app.ingestion.ingest_public_acts import _strip_noise, _is_repealed_stub, _extract_row_fields

    noisy = "[Context: This section is from BNS 2023.]\n\n103. Punishment\ufffdWhoever commits murder."
    cleaned = _strip_noise(noisy)
    assert not cleaned.startswith("[Context:")
    assert "\ufffd" not in cleaned
    assert "Whoever commits murder." in cleaned

    assert _is_repealed_stub("[Repealed by the A. O. 1950]") is True
    assert _is_repealed_stub("Too short") is True
    assert _is_repealed_stub("Whoever commits theft shall be punished with imprisonment up to three years.") is False

    coi_row = {"article": 21, "title": "Protection of life", "description": "No person shall be deprived of his life."}
    sec, title, text, chapter = _extract_row_fields(coi_row, "constitution", "COI")
    assert sec == "Article 21"
    assert chapter == "Constitution of India"
    assert "deprived of his life" in text


def test_case_law_effective_date_parsing():
    from backend.app.ingestion.ingest_case_law import _parse_effective_date

    assert _parse_effective_date("2018-08-01", "2018") == "2018-08-01"
    assert _parse_effective_date("", "2021") == "2021-01-01"
    assert _parse_effective_date("", "0") is None
