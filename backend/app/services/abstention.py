from typing import List, Tuple, Optional
from backend.app.config import settings
from backend.app.models.schemas import ScoredEvidence, SupportDecision, AtomicClaim, ClaimStatus
from backend.app.utils.logger import get_logger

logger = get_logger("abstention")

class AbstentionEngine:
    @staticmethod
    def evaluate(
        query: str,
        evidence: List[ScoredEvidence],
        claims: List[AtomicClaim],
        support_score: float,
        preliminary_decision: SupportDecision
    ) -> Tuple[SupportDecision, Optional[str]]:
        foreign_jurisdictions = ["french", "us code", "california", "uk law", "singapore", "paris", "cyber code"]
        q_lower = query.lower()
        if any(fj in q_lower for fj in foreign_jurisdictions):
            return (
                SupportDecision.OUT_OF_SCOPE,
                "This query references foreign jurisdictions or fictitious statutes outside Indian statutory law (IPC, BNS, CrPC, BNSS, IT Act). Authoritative Indian legislative gazettes do not cover these laws."
            )

        if not evidence:
            return (
                SupportDecision.INSUFFICIENT_EVIDENCE,
                "No relevant provisions or matching statutory sections could be found in the authoritative Indian legal database for this specific scenario."
            )

        top_score = max([e.rerank_score or e.hybrid_score or 0.0 for e in evidence])
        if top_score < settings.RERANK_THRESHOLD:
            return (
                SupportDecision.INSUFFICIENT_EVIDENCE,
                "The retrieved legal provisions only tangentially relate to your question and do not directly address the specific legal scenario."
            )

        if support_score < settings.ABSTENTION_THRESHOLD:
            # Identify which claims were unverified to explain to the citizen
            unsupported = [c.claim for c in claims if c.status != ClaimStatus.SUPPORTED]
            if unsupported:
                sample_claim = unsupported[0].strip()
                if len(sample_claim) > 85:
                    sample_claim = sample_claim[:82] + "..."
                return (
                    SupportDecision.INSUFFICIENT_EVIDENCE,
                    f"While relevant statutes were identified, key details in the answer (such as \"{sample_claim}\") could not be strictly confirmed in the primary statutory text. The system provides this as unverified guidance to ensure transparency."
                )
            return (
                SupportDecision.INSUFFICIENT_EVIDENCE,
                "The retrieved statutes only partially support the answer. Specific penal or procedural details could not be fully verified against authoritative India Code gazettes."
            )

        return (preliminary_decision, None)
