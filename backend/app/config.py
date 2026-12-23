import os
from typing import List
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# Prevent lengthy huggingface network retries when cached models are present locally
hf_cache = os.path.expanduser("~/.cache/huggingface/hub")
if os.path.exists(hf_cache):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

class Settings(BaseModel):
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
    FALLBACK_GROQ_MODEL: str = os.getenv("FALLBACK_GROQ_MODEL", "openai/gpt-oss-120b")
    
    # LLM Provider Configuration (ollama | groq | fallback)
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "nyaya-3b-v3")
    OLLAMA_HF_GGUF_TAG: str = os.getenv("OLLAMA_HF_GGUF_TAG", "hf.co/mradermacher/nyaya-3b-v3-GGUF")
    
    BM25_WEIGHT: float = float(os.getenv("BM25_WEIGHT", "0.5"))
    VECTOR_WEIGHT: float = float(os.getenv("VECTOR_WEIGHT", "0.5"))
    TOP_K_RETRIEVAL: int = int(os.getenv("TOP_K_RETRIEVAL", "50"))
    TOP_K_RERANK: int = int(os.getenv("TOP_K_RERANK", "5"))
    
    RERANK_THRESHOLD: float = float(os.getenv("RERANK_THRESHOLD", "0.10"))
    ENTAILMENT_THRESHOLD: float = float(os.getenv("ENTAILMENT_THRESHOLD", "0.65"))
    CONTRADICTION_THRESHOLD: float = float(os.getenv("CONTRADICTION_THRESHOLD", "0.50"))
    ABSTENTION_THRESHOLD: float = float(os.getenv("ABSTENTION_THRESHOLD", "0.60"))
    SUPPORT_THRESHOLD: float = float(os.getenv("SUPPORT_THRESHOLD", "0.80"))
    
    EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    ALLOWED_ORIGINS: str = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000"
    )

    @property
    def cors_origins(self) -> List[str]:
        origins = [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]
        return origins or ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    RAW_DATA_DIR: str = os.path.join(DATA_DIR, "raw")
    PROCESSED_DATA_PATH: str = os.path.join(DATA_DIR, "processed", "legal_corpus.json")
    CASE_LAW_DATA_PATH: str = os.path.join(DATA_DIR, "processed", "case_law_corpus.json")
    EMBEDDING_CACHE_DIR: str = os.path.join(DATA_DIR, "processed", "cache")
    EVALUATION_DATA_PATH: str = os.path.join(DATA_DIR, "evaluation", "evaluation_dataset.json")
    RESULTS_DIR: str = os.path.join(BASE_DIR, "evaluation", "results")

settings = Settings()
