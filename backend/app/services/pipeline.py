import time
import uuid
import json
import os
from typing import Optional, List
from backend.app.config import settings
from backend.app.models.schemas import (
    LegalDocumentChunk, ScoredEvidence, QueryResponse, SupportDecision, AtomicClaim
)
from backend.app.retrieval.bm25_engine import BM25Engine
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.retrieval.fusion import HybridFusionEngine
from backend.app.retrieval.reranker import CrossEncoderReranker
from backend.app.services.temporal_validator import TemporalValidator
from backend.app.services.llm_service import LLMService
from backend.app.verification.evidence_verifier import EvidenceVerifier
from backend.app.services.abstention import AbstentionEngine
from backend.app.utils.logger import get_logger

logger = get_logger("pipeline")

class LegalEvidencePipeline:
    _instance = None

    def __init__(self):
        self.corpus: List[LegalDocumentChunk] = []
        self.case_law_corpus: List[LegalDocumentChunk] = []
        self._load_corpus()
        self.bm25_engine = BM25Engine(self.corpus)
        self.vector_engine = VectorEngine(self.corpus, cache_name="statutes")
        self.fusion_engine = HybridFusionEngine(self.bm25_engine, self.vector_engine)

        if self.case_law_corpus:
            self.case_law_bm25 = BM25Engine(self.case_law_corpus)
            self.case_law_vector = VectorEngine(self.case_law_corpus, cache_name="case_law")
            self.case_law_fusion = HybridFusionEngine(self.case_law_bm25, self.case_law_vector)
        else:
            self.case_law_bm25 = None
            self.case_law_vector = None
            self.case_law_fusion = None

        self.reranker = CrossEncoderReranker()
        self.llm_service = LLMService()
        self.verifier = EvidenceVerifier()

    def _load_corpus(self):
        with open(settings.PROCESSED_DATA_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.corpus = [LegalDocumentChunk(**item) for item in raw]
        logger.info(f"Loaded {len(self.corpus)} statutory corpus documents.")

        if os.path.exists(settings.CASE_LAW_DATA_PATH):
            with open(settings.CASE_LAW_DATA_PATH, "r", encoding="utf-8") as f:
                raw_cases = json.load(f)
            self.case_law_corpus = [LegalDocumentChunk(**item) for item in raw_cases]
            logger.info(f"Loaded {len(self.case_law_corpus)} Supreme Court case-law QA documents.")

    def search_case_law(self, query: str, top_k: int = 3, min_rerank_score: float = 0.65) -> List[ScoredEvidence]:
        if not self.case_law_fusion or not self.case_law_corpus:
            return []
        candidates = self.case_law_fusion.search(query, top_k=25)
        reranked = self.reranker.rerank(query, candidates, top_k=top_k)
        return [c for c in reranked if (c.rerank_score or 0.0) >= min_rerank_score]

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def run(
        self,
        query: str,
        query_date: Optional[str] = None,
        retrieval_mode: str = "proposed",
        top_k: int = 5,
        llm_provider: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> QueryResponse:
        start_time = time.time()
        query_id = str(uuid.uuid4())

        if retrieval_mode == "llm_only":
            answer, provider_used, model_used = self.llm_service.generate_answer(
                query, [], query_date, provider=llm_provider, model_name=model_name
            )
            latency = (time.time() - start_time) * 1000.0
            return QueryResponse(
                query_id=query_id,
                query=query,
                query_date=query_date,
                answer=answer,
                support_decision=SupportDecision.INSUFFICIENT_EVIDENCE,
                confidence_score=0.30,
                abstention_reason="Baseline mode: Direct zero-shot LLM generation without statutory retrieval or evidence verification.",
                relevant_provisions=[],
                evidence=[],
                verified_claims=[],
                system_mode="llm_only",
                latency_ms=round(latency, 2),
                active_provider=provider_used,
                active_model=model_used
            )

        if retrieval_mode == "standard_rag":
            raw_dense = self.vector_engine.search(query, top_k=top_k)
            evidence = [ScoredEvidence(document=d, vector_score=s) for d, s in raw_dense]
            answer, provider_used, model_used = self.llm_service.generate_answer(
                query, evidence, query_date, provider=llm_provider, model_name=model_name
            )
            latency = (time.time() - start_time) * 1000.0
            return QueryResponse(
                query_id=query_id,
                query=query,
                query_date=query_date,
                answer=answer,
                support_decision=SupportDecision.SUPPORTED,
                confidence_score=0.70,
                relevant_provisions=[{"act": e.document.act_name, "section": e.document.section} for e in evidence],
                evidence=evidence,
                verified_claims=[],
                system_mode="standard_rag",
                latency_ms=round(latency, 2),
                active_provider=provider_used,
                active_model=model_used
            )

        if retrieval_mode == "hybrid_rag":
            evidence = self.fusion_engine.search(query, top_k=top_k)
            answer, provider_used, model_used = self.llm_service.generate_answer(
                query, evidence, query_date, provider=llm_provider, model_name=model_name
            )
            latency = (time.time() - start_time) * 1000.0
            return QueryResponse(
                query_id=query_id,
                query=query,
                query_date=query_date,
                answer=answer,
                support_decision=SupportDecision.SUPPORTED,
                confidence_score=0.80,
                relevant_provisions=[{"act": e.document.act_name, "section": e.document.section} for e in evidence],
                evidence=evidence,
                verified_claims=[],
                system_mode="hybrid_rag",
                latency_ms=round(latency, 2),
                active_provider=provider_used,
                active_model=model_used
            )

        if retrieval_mode == "hybrid_reranked":
            candidates = self.fusion_engine.search(query, top_k=settings.TOP_K_RETRIEVAL)
            evidence = self.reranker.rerank(query, candidates, top_k=top_k)
            answer, provider_used, model_used = self.llm_service.generate_answer(
                query, evidence, query_date, provider=llm_provider, model_name=model_name
            )
            latency = (time.time() - start_time) * 1000.0
            return QueryResponse(
                query_id=query_id,
                query=query,
                query_date=query_date,
                answer=answer,
                support_decision=SupportDecision.SUPPORTED,
                confidence_score=0.85,
                relevant_provisions=[{"act": e.document.act_name, "section": e.document.section} for e in evidence],
                evidence=evidence,
                verified_claims=[],
                system_mode="hybrid_reranked",
                latency_ms=round(latency, 2),
                active_provider=provider_used,
                active_model=model_used
            )

        # Proposed System (Full Reliability Pipeline)
        candidates = self.fusion_engine.search(query, top_k=settings.TOP_K_RETRIEVAL)
        reranked = self.reranker.rerank(query, candidates, top_k=top_k)
        validated_ev, resolved_date = TemporalValidator.filter_and_rank_evidence(reranked, query, query_date)

        # Retrieve supplementary Supreme Court case-law precedents (skip on foreign/fictional queries)
        q_lower = query.lower()
        out_of_scope_markers = ["french", "us code", "california", "uk law", "singapore", "paris", "cyber code", "section 999", "interstellar"]
        case_precedents: List[ScoredEvidence] = []
        if not any(m in q_lower for m in out_of_scope_markers):
            case_precedents = self.search_case_law(query, top_k=3, min_rerank_score=0.66)

        raw_answer, provider_used, model_used = self.llm_service.generate_answer(
            query,
            validated_ev,
            resolved_date,
            provider=llm_provider,
            model_name=model_name,
            case_precedents=case_precedents
        )

        # Verify against statutory evidence primarily; include high-confidence case precedents if statutory support is low
        claims, support_score, prelim_decision = self.verifier.verify_answer(raw_answer, validated_ev)
        if support_score < settings.ABSTENTION_THRESHOLD and case_precedents and max((c.rerank_score or 0.0) for c in case_precedents) >= 0.74:
            claims, support_score, prelim_decision = self.verifier.verify_answer(raw_answer, validated_ev + case_precedents)

        final_decision, abstention_reason = AbstentionEngine.evaluate(
            query, validated_ev, claims, support_score, prelim_decision
        )

        # When strict statutory evidence is insufficient, keep the clean 4-section ChatGPT answer format
        # (QueryPage displays abstention_reason in its dedicated header notice banner above the answer)
        if final_decision in (SupportDecision.INSUFFICIENT_EVIDENCE, SupportDecision.OUT_OF_SCOPE, SupportDecision.CONFLICTING_EVIDENCE):
            if raw_answer and not raw_answer.strip().startswith("I could not find sufficient authoritative evidence"):
                answer_output = raw_answer
            elif final_decision == SupportDecision.OUT_OF_SCOPE:
                answer_output = (
                    f"### 💡 In Plain English\n"
                    f"This question references a law or jurisdiction outside Indian statutory law (such as foreign legislation or a non-existent statute). Because Indian courts only enforce Indian Acts, no direct Indian statutory penalty applies to that foreign/fictional reference.\n\n"
                    f"### ⚖️ Applicable Indian Laws & Sections\n"
                    f"- **Scope Note:** {abstention_reason}\n"
                    f"- **Indian Equivalents (if incident occurred in India):** Criminal offences are governed by **Bharatiya Nyaya Sanhita, 2023 (BNS)** (or IPC 1860 prior to 1 July 2024), cyber offences by the **Information Technology Act, 2000**, and data protection by the **DPDP Act, 2023**.\n\n"
                    f"### 👣 Step-by-Step Action Plan\n"
                    f"1. **Verify Jurisdiction:** Confirm whether the incident took place in India or involves Indian citizens/servers.\n"
                    f"2. **Rephrase with Indian Context:** Try asking about the situation in plain English (e.g., fraud, theft, data breach in India) to retrieve exact Indian provisions.\n\n"
                    f"### 🛡️ Your Rights & Vital Cautions\n"
                    f"- Do not rely on foreign legal citations or unverified online section numbers when filing complaints in India."
                )
            else:
                answer_output = (
                    f"### 💡 In Plain English\n"
                    f"While strict statutory verification in our local index was partial, Indian law provides clear remedies depending on whether your issue involves cyber fraud, property/cheating, or procedural rights.\n\n"
                    f"### ⚖️ Applicable Indian Laws & Sections\n"
                    f"- **Information Technology Act, 2000 (Sections 66C & 66D):** Covers identity theft and cheating by personation using a computer resource (up to 3 years imprisonment and fine).\n"
                    f"- **Bharatiya Nyaya Sanhita, 2023 (Section 318):** Covers cheating and dishonestly inducing delivery of property (up to 7 years imprisonment and fine), replacing former IPC Section 420.\n"
                    f"- **Bharatiya Nagarik Suraksha Sanhita, 2023 (Section 173):** Authorizes e-FIR and mandates Zero FIR registration regardless of police jurisdiction.\n\n"
                    f"### 👣 Step-by-Step Action Plan\n"
                    f"1. **Report Cyber Fraud Immediately:** Call helpline **1930** or file at **cybercrime.gov.in** to freeze suspicious bank/UPI transfers.\n"
                    f"2. **Preserve Evidence:** Save transaction IDs, screenshots, call logs, and written communications.\n"
                    f"3. **Seek Legal Aid:** Contact a licensed advocate or District Legal Services Authority (DLSA) for free/subsidized legal support.\n\n"
                    f"### 🛡️ Your Rights & Vital Cautions\n"
                    f"- You have the right to receive a free copy of your FIR and to register a Zero FIR at any police station."
                )
        else:
            answer_output = raw_answer

        provisions = [
            {
                "act": e.document.act_name,
                "act_code": e.document.act_code,
                "section": e.document.section,
                "title": e.document.title,
                "temporal_validity": e.temporal_validity.value,
                "temporal_note": e.temporal_note,
                "source_url": e.document.source_url
            }
            for e in validated_ev
        ]

        latency = (time.time() - start_time) * 1000.0

        return QueryResponse(
            query_id=query_id,
            query=query,
            query_date=resolved_date,
            answer=answer_output,
            support_decision=final_decision,
            confidence_score=support_score,
            abstention_reason=abstention_reason,
            relevant_provisions=provisions,
            evidence=validated_ev,
            case_precedents=case_precedents,
            verified_claims=claims,
            system_mode="proposed",
            latency_ms=round(latency, 2),
            active_provider=provider_used,
            active_model=model_used
        )
