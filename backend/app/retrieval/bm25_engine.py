import json
import re
from typing import List, Tuple
from rank_bm25 import BM25Okapi
from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk, ScoredEvidence
from backend.app.utils.logger import get_logger

logger = get_logger("bm25_engine")

LEGAL_STOPWORDS = {
    "a", "an", "the", "and", "or", "in", "of", "to", "for", "with", "on", "at", "by", "from",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "shall", "may", "herein", "therein", "whereby", "whereas", "thereto", "aforesaid"
}

def tokenize_legal_text(text: str) -> List[str]:
    text = text.lower()
    tokens = re.findall(r'[a-z0-9]+', text)
    return [t for t in tokens if t not in LEGAL_STOPWORDS and len(t) > 1]

class BM25Engine:
    def __init__(self, corpus: List[LegalDocumentChunk] = None):
        self.corpus: List[LegalDocumentChunk] = corpus or []
        self.bm25: BM25Okapi = None
        if self.corpus:
            self._build_index()

    def _build_index(self):
        tokenized_corpus = []
        for doc in self.corpus:
            full_text = f"{doc.act_name} {doc.act_code} Section {doc.section} {doc.title} {doc.text}"
            tokenized_corpus.append(tokenize_legal_text(full_text))
        self.bm25 = BM25Okapi(tokenized_corpus)
        logger.info(f"Built BM25 index over {len(self.corpus)} statutory chunks.")

    def search(self, query: str, top_k: int = 50) -> List[Tuple[LegalDocumentChunk, float]]:
        if not self.bm25 or not self.corpus:
            return []
        tokens = tokenize_legal_text(query)
        if not tokens:
            return []
        raw_scores = self.bm25.get_scores(tokens)
        max_score = max(raw_scores) if len(raw_scores) > 0 and max(raw_scores) > 0 else 1.0
        
        # Pair documents with normalized score
        results = []
        for doc, score in zip(self.corpus, raw_scores):
            norm_score = float(score / max_score) if max_score > 0 else 0.0
            if norm_score > 0.0:
                results.append((doc, norm_score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
