from typing import List, Dict
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk, ScoredEvidence
from backend.app.retrieval.bm25_engine import BM25Engine
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.logger import get_logger
from backend.app.utils.text_cleaner import expand_statutory_crosswalk

logger = get_logger("fusion")

class HybridFusionEngine:
    def __init__(self, bm25_engine: BM25Engine, vector_engine: VectorEngine):
        self.bm25_engine = bm25_engine
        self.vector_engine = vector_engine

    def search(
        self,
        query: str,
        top_k: int = 50,
        bm25_weight: float = None,
        vector_weight: float = None,
        rrf_k: int = 60
    ) -> List[ScoredEvidence]:
        w_bm25 = bm25_weight if bm25_weight is not None else settings.BM25_WEIGHT
        w_vec = vector_weight if vector_weight is not None else settings.VECTOR_WEIGHT

        expanded_query = expand_statutory_crosswalk(query)
        bm25_results = self.bm25_engine.search(expanded_query, top_k=top_k)
        vector_results = self.vector_engine.search(expanded_query, top_k=top_k)

        # Map document_id -> ScoredEvidence
        doc_map: Dict[str, ScoredEvidence] = {}

        # Process BM25 ranks
        for rank, (doc, score) in enumerate(bm25_results, start=1):
            rrf_score = w_bm25 / (rrf_k + rank)
            if doc.document_id not in doc_map:
                doc_map[doc.document_id] = ScoredEvidence(
                    document=doc,
                    bm25_score=round(score, 4),
                    vector_score=0.0,
                    hybrid_score=round(rrf_score, 4)
                )
            else:
                doc_map[doc.document_id].bm25_score = round(score, 4)
                doc_map[doc.document_id].hybrid_score += round(rrf_score, 4)

        # Process Vector ranks
        for rank, (doc, score) in enumerate(vector_results, start=1):
            rrf_score = w_vec / (rrf_k + rank)
            if doc.document_id not in doc_map:
                doc_map[doc.document_id] = ScoredEvidence(
                    document=doc,
                    bm25_score=0.0,
                    vector_score=round(score, 4),
                    hybrid_score=round(rrf_score, 4)
                )
            else:
                doc_map[doc.document_id].vector_score = round(score, 4)
                doc_map[doc.document_id].hybrid_score += round(rrf_score, 4)

        combined = list(doc_map.values())
        combined.sort(key=lambda x: x.hybrid_score, reverse=True)
        return combined[:top_k]
