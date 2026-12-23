import numpy as np
from typing import List
from backend.app.config import settings
from backend.app.models.schemas import ScoredEvidence
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.logger import get_logger

logger = get_logger("reranker")

class CrossEncoderReranker:
    def __init__(self):
        # We reuse the shared SentenceTransformer singleton for memory and boot efficiency
        self.encoder = VectorEngine._load_model()

    def rerank(self, query: str, candidates: List[ScoredEvidence], top_k: int = 5) -> List[ScoredEvidence]:
        if not candidates:
            return []
        
        query_emb = self.encoder.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        passages = [
            f"Act: {c.document.act_name} Section {c.document.section} {c.document.title}: {c.document.text}"
            for c in candidates
        ]
        doc_embs = self.encoder.encode(passages, convert_to_numpy=True, normalize_embeddings=True)
        sims = np.dot(doc_embs, query_emb.T).squeeze(axis=1)

        reranked = []
        for cand, sim in zip(candidates, sims):
            # Scale similarity to [0, 1] range
            rerank_score = float(max(0.0, min(1.0, (sim + 1.0) / 2.0)))
            cand.rerank_score = round(rerank_score, 4)
            if cand.rerank_score >= settings.RERANK_THRESHOLD:
                reranked.append(cand)

        reranked.sort(key=lambda x: x.rerank_score, reverse=True)
        logger.debug(
            f"Reranked {len(candidates)} candidates -> {len(reranked)} passing threshold {settings.RERANK_THRESHOLD}"
        )
        return reranked[:top_k]
