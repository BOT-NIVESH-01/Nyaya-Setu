import json
import os
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk
from backend.app.retrieval.bm25_engine import BM25Engine
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.logger import get_logger

logger = get_logger("build_index")

def build():
    corpus_path = settings.PROCESSED_DATA_PATH
    if not os.path.exists(corpus_path):
        raise FileNotFoundError(f"Corpus not found at {corpus_path}. Run ingest_documents.py first.")
    
    with open(corpus_path, "r", encoding="utf-8") as f:
        raw_chunks = json.load(f)
    
    corpus = [LegalDocumentChunk(**item) for item in raw_chunks]
    logger.info(f"Loaded {len(corpus)} legal chunks.")
    
    bm25 = BM25Engine(corpus)
    vector = VectorEngine(corpus)
    logger.info("BM25 and Dense Vector indices successfully built in memory.")
    return bm25, vector

if __name__ == "__main__":
    build()
