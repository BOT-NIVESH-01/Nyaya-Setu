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
