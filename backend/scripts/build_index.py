import json
import os
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk
from backend.app.retrieval.bm25_engine import BM25Engine
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.logger import get_logger

logger = get_logger("build_index")


def _build_corpus_indices(json_path: str, cache_name: str):
    with open(json_path, "r", encoding="utf-8") as f:
        raw_chunks = json.load(f)
    corpus = [LegalDocumentChunk(**item) for item in raw_chunks]
    logger.info(f"Loaded {len(corpus)} chunks for '{cache_name}'.")
    bm25 = BM25Engine(corpus)
    vector = VectorEngine(corpus, cache_name=cache_name)
    return bm25, vector


def build():
    if not os.path.exists(settings.PROCESSED_DATA_PATH):
        raise FileNotFoundError(f"Corpus not found at {settings.PROCESSED_DATA_PATH}.")

    statutes_bm25, statutes_vec = _build_corpus_indices(settings.PROCESSED_DATA_PATH, "statutes")
    case_bm25, case_vec = (None, None)
    if os.path.exists(settings.CASE_LAW_DATA_PATH):
        case_bm25, case_vec = _build_corpus_indices(settings.CASE_LAW_DATA_PATH, "case_law")

    logger.info("Dual-corpus BM25 and disk-cached Vector indices verified.")
    return (statutes_bm25, statutes_vec), (case_bm25, case_vec)


if __name__ == "__main__":
    build()
