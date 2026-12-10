import hashlib
import json
import os
import numpy as np
from typing import List, Optional, Tuple
from sentence_transformers import SentenceTransformer
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk
from backend.app.utils.logger import get_logger

logger = get_logger("vector_engine")

class VectorEngine:
    _instance = None
    _model = None

    def __init__(self, corpus: List[LegalDocumentChunk] = None, cache_name: Optional[str] = None):
        self.corpus: List[LegalDocumentChunk] = corpus or []
        self.cache_name = cache_name
        self.embeddings: np.ndarray = None
        self._load_model()
        if self.corpus:
            self._build_index()

    @classmethod
    def _load_model(cls):
        if cls._model is None:
            logger.info(f"Loading SentenceTransformer model: {settings.EMBEDDING_MODEL_NAME}")
            cls._model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        return cls._model

    def _compute_corpus_fingerprint(self) -> str:
        hasher = hashlib.sha256()
        hasher.update(settings.EMBEDDING_MODEL_NAME.encode("utf-8"))
        hasher.update(str(len(self.corpus)).encode("utf-8"))
        for doc in self.corpus:
            hasher.update(doc.document_id.encode("utf-8"))
            hasher.update(doc.text.encode("utf-8"))
        return hasher.hexdigest()

    def _build_index(self):
        fingerprint = self._compute_corpus_fingerprint() if self.cache_name else None
        cache_npy = None
        cache_meta = None

        if self.cache_name:
            os.makedirs(settings.EMBEDDING_CACHE_DIR, exist_ok=True)
            cache_npy = os.path.join(settings.EMBEDDING_CACHE_DIR, f"{self.cache_name}_embeddings.npy")
            cache_meta = os.path.join(settings.EMBEDDING_CACHE_DIR, f"{self.cache_name}_meta.json")

            if os.path.exists(cache_npy) and os.path.exists(cache_meta):
                try:
                    with open(cache_meta, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                    if (
                        meta.get("fingerprint") == fingerprint
                        and meta.get("count") == len(self.corpus)
                        and meta.get("model") == settings.EMBEDDING_MODEL_NAME
                    ):
                        loaded = np.load(cache_npy)
                        if loaded.shape[0] == len(self.corpus):
                            self.embeddings = loaded
                            logger.info(
                                f"Loaded cached embeddings '{self.cache_name}' shape={self.embeddings.shape} from disk."
                            )
                            return
                except Exception as e:
                    logger.warning(f"Failed to load embedding cache '{self.cache_name}': {e}")

        texts = []
        for doc in self.corpus:
            passage = f"Act: {doc.act_name} | Section: {doc.section} - {doc.title} | {doc.text}"
            texts.append(passage)

        self.embeddings = self._model.encode(
            texts,
            batch_size=128,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        logger.info(f"Generated embeddings shape: {self.embeddings.shape}")

        if self.cache_name and cache_npy and cache_meta:
            try:
                np.save(cache_npy, self.embeddings)
                with open(cache_meta, "w", encoding="utf-8") as f:
                    json.dump(
                        {
                            "cache_name": self.cache_name,
                            "model": settings.EMBEDDING_MODEL_NAME,
                            "count": len(self.corpus),
                            "fingerprint": fingerprint,
                        },
                        f,
                        indent=2,
                    )
                logger.info(f"Saved disk embedding cache '{self.cache_name}' to {cache_npy}")
            except Exception as e:
                logger.warning(f"Failed to persist embedding cache '{self.cache_name}': {e}")

    def search(self, query: str, top_k: int = 50) -> List[Tuple[LegalDocumentChunk, float]]:
        if self.embeddings is None or not self.corpus:
            return []
        query_vec = self._model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        similarities = np.dot(self.embeddings, query_vec.T).squeeze(axis=1)
        
        indexed_scores = [(self.corpus[i], float(similarities[i])) for i in range(len(self.corpus))]
        indexed_scores.sort(key=lambda x: x[1], reverse=True)
        return indexed_scores[:top_k]
