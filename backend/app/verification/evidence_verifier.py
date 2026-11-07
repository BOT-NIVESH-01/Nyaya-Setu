import numpy as np
from typing import List, Tuple
from backend.app.config import settings
from backend.app.models.schemas import AtomicClaim, ClaimStatus, ScoredEvidence, SupportDecision
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.verification.claim_extractor import extract_claims_from_text
from backend.app.utils.logger import get_logger

logger = get_logger("evidence_verifier")

class EvidenceVerifier:
    def __init__(self):
        # We reuse the shared SentenceTransformer singleton for memory and boot efficiency
        self.encoder = VectorEngine._load_model()

    def verify_answer(
        self,
        answer: str,
        evidence: List[ScoredEvidence]
    ) -> Tuple[List[AtomicClaim], float, SupportDecision]:
        if not evidence:
            return [], 0.0, SupportDecision.INSUFFICIENT_EVIDENCE

        claims_raw = extract_claims_from_text(answer)
        if not claims_raw:
            return [], 0.0, SupportDecision.INSUFFICIENT_EVIDENCE

        evidence_texts = [
            f"{e.document.act_name} Section {e.document.section} {e.document.title}: {e.document.text}"
            for e in evidence
        ]
        ev_embs = self.encoder.encode(evidence_texts, convert_to_numpy=True, normalize_embeddings=True)
        claim_embs = self.encoder.encode(claims_raw, convert_to_numpy=True, normalize_embeddings=True)

        verified_claims: List[AtomicClaim] = []
        entailment_count = 0

        sim_matrix = np.dot(claim_embs, ev_embs.T)

        for i, claim_text in enumerate(claims_raw):
            scores = sim_matrix[i]
            best_idx = int(np.argmax(scores))
            best_score = float(scores[best_idx])
            best_ev = evidence[best_idx]

            if best_score >= settings.ENTAILMENT_THRESHOLD:
                status = ClaimStatus.SUPPORTED
                entailment_count += 1
                explanation = f"Supported by {best_ev.document.act_code} Sec {best_ev.document.section} (similarity: {best_score:.2f})"
            elif best_score < 0.20:
                status = ClaimStatus.UNKNOWN
                explanation = f"Low textual alignment with retrieved evidence (score: {best_score:.2f})"
            else:
                status = ClaimStatus.UNKNOWN
                explanation = f"Partial alignment (score: {best_score:.2f})"

            verified_claims.append(AtomicClaim(
                claim=claim_text,
                evidence_ids=[best_ev.document.document_id],
                status=status,
                score=round(best_score, 4),
                explanation=explanation
            ))

        overall_score = round(float(entailment_count / len(claims_raw)), 4) if claims_raw else 0.0

        if overall_score >= settings.SUPPORT_THRESHOLD:
            decision = SupportDecision.SUPPORTED
        elif overall_score >= settings.ABSTENTION_THRESHOLD:
            decision = SupportDecision.PARTIALLY_SUPPORTED
        else:
            decision = SupportDecision.INSUFFICIENT_EVIDENCE

        return verified_claims, overall_score, decision
