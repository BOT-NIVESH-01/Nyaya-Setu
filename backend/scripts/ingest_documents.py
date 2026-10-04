import json
import os
from backend.app.config import settings
from backend.app.utils.logger import get_logger

logger = get_logger("ingest_documents")

def ingest():
    input_path = os.path.join(settings.DATA_DIR, "processed", "legal_corpus.json")
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    logger.info(f"Ingested {len(data)} authoritative legal sections successfully.")
    return data

if __name__ == "__main__":
    ingest()
