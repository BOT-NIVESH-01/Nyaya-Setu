import pytest
from backend.app.models.schemas import SupportDecision
from backend.app.services.abstention import AbstentionEngine

def test_out_of_scope_abstention():
    query = "What is the compensation under French Civil Code Article 1382?"
    decision, reason = AbstentionEngine.evaluate(
        query=query,
        evidence=[],
        claims=[],
        support_score=0.0,
        preliminary_decision=SupportDecision.INSUFFICIENT_EVIDENCE
    )
    assert decision == SupportDecision.OUT_OF_SCOPE
    assert "jurisdictions" in reason.lower()

def test_no_evidence_abstention():
    query = "What is the penalty for interstellar hyperdrive violations in Mumbai?"
    decision, reason = AbstentionEngine.evaluate(
        query=query,
        evidence=[],
        claims=[],
        support_score=0.0,
        preliminary_decision=SupportDecision.INSUFFICIENT_EVIDENCE
    )
    assert decision == SupportDecision.INSUFFICIENT_EVIDENCE
    assert "no relevant provisions" in reason.lower()


from backend.app.models.schemas import AtomicClaim, ClaimStatus, LegalDocumentChunk, ScoredEvidence


def _sample_evidence(rerank_score: float = 0.85):
    doc = LegalDocumentChunk(
        document_id="BNS_318",
        act_name="Bharatiya Nyaya Sanhita, 2023",
        act_code="BNS",
        section="318",
        title="Cheating",
        text="Whoever cheats and dishonestly induces delivery of property shall be punished.",
        source="India Code",
        source_url="https://indiacode.nic.in",
        version="2023",
    )
    return [ScoredEvidence(document=doc, rerank_score=rerank_score)]


def test_low_rerank_score_abstention():
    decision, reason = AbstentionEngine.evaluate(
        query="What law applies to property disputes?",
        evidence=_sample_evidence(rerank_score=0.05),
        claims=[],
        support_score=0.0,
        preliminary_decision=SupportDecision.INSUFFICIENT_EVIDENCE,
    )
    assert decision == SupportDecision.INSUFFICIENT_EVIDENCE
    assert "tangentially" in reason.lower()


def test_low_support_score_abstention_quotes_unverified_claim():
    claims = [
        AtomicClaim(claim="Penalty includes mandatory 20-year exile from the state.", status=ClaimStatus.UNKNOWN, score=0.25)
    ]
    decision, reason = AbstentionEngine.evaluate(
        query="What is the punishment for cheating under BNS?",
        evidence=_sample_evidence(rerank_score=0.80),
        claims=claims,
        support_score=0.35,
        preliminary_decision=SupportDecision.INSUFFICIENT_EVIDENCE,
    )
    assert decision == SupportDecision.INSUFFICIENT_EVIDENCE
    assert "could not be strictly confirmed" in reason.lower()


def test_supported_query_passes_abstention_gate():
    claims = [
        AtomicClaim(claim="Section 318 BNS punishes cheating.", status=ClaimStatus.SUPPORTED, score=0.90)
    ]
    decision, reason = AbstentionEngine.evaluate(
        query="What is cheating under BNS?",
        evidence=_sample_evidence(rerank_score=0.85),
        claims=claims,
        support_score=1.0,
        preliminary_decision=SupportDecision.SUPPORTED,
    )
    assert decision == SupportDecision.SUPPORTED
    assert reason is None
