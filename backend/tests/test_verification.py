import pytest
from backend.app.models.schemas import LegalDocumentChunk, ScoredEvidence, ClaimStatus, SupportDecision
from backend.app.verification.evidence_verifier import EvidenceVerifier
from backend.app.verification.claim_extractor import extract_claims_from_text

def test_claim_extraction():
    text = "Section 66D of the IT Act penalizes cheating by personation with up to 3 years imprisonment. The fine can extend to 1 lakh rupees. This system provides legal information and research assistance."
    claims = extract_claims_from_text(text)
    assert len(claims) == 2
    assert "Section 66D" in claims[0]
    assert "1 lakh rupees" in claims[1]

def test_evidence_verification():
    verifier = EvidenceVerifier()
    doc = LegalDocumentChunk(
        document_id="IT_66D",
        act_name="Information Technology Act, 2000",
        act_code="IT_ACT",
        section="66D",
        title="Punishment for cheating by personation by using computer resource",
        text="Whoever, by means of any communication device or computer resource cheats by personating, shall be punished with imprisonment of either description for a term which may extend to three years and shall also be liable to fine which may extend to one lakh rupees.",
        source="India Code",
        source_url="https://indiacode.nic.in",
        version="2008"
    )
    evidence = [ScoredEvidence(document=doc, hybrid_score=0.95)]
    answer = "Under Section 66D of the IT Act, whoever cheats by personating using a computer resource is punished with up to three years imprisonment and a fine up to one lakh rupees."
    
    claims, score, decision = verifier.verify_answer(answer, evidence)
    assert len(claims) > 0
    assert claims[0].status == ClaimStatus.SUPPORTED
    assert score >= 0.80
    assert decision == SupportDecision.SUPPORTED
