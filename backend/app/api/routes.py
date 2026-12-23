import os
import json
import time
from fastapi import APIRouter, HTTPException
from backend.app.config import settings
from backend.app.models.schemas import (
    QueryRequest, QueryResponse, SearchRequest, SearchResponse,
    VerificationRequest, VerificationResponse, ScoredEvidence,
    LLMStatusResponse, ChatRequest, ChatResponse, ChatMessage
)
from backend.app.services.pipeline import LegalEvidencePipeline
from backend.app.evaluation.benchmark_runner import BenchmarkRunner
from backend.app.utils.logger import get_logger

logger = get_logger("routes")
router = APIRouter()

@router.post("/query", response_model=QueryResponse)
def handle_query(req: QueryRequest):
    pipeline = LegalEvidencePipeline.get_instance()
    try:
        return pipeline.run(
            query=req.query,
            query_date=req.query_date,
            retrieval_mode=req.retrieval_mode or "proposed",
            top_k=req.top_k or 5,
            llm_provider=req.llm_provider,
            model_name=req.model_name
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error handling query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat", response_model=ChatResponse)
def handle_chat(req: ChatRequest):
    pipeline = LegalEvidencePipeline.get_instance()
    start_t = time.time()
    try:
        user_messages = [m for m in req.messages if m.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="No user message provided in conversation.")

        latest_query = user_messages[-1].content.strip()
        if len(latest_query) < 3:
            raise HTTPException(status_code=422, detail="Latest user message must be at least 3 characters.")
        # 1. Retrieve relevant statutory provisions + Supreme Court case precedents
        candidates = pipeline.fusion_engine.search(latest_query, top_k=settings.TOP_K_RETRIEVAL)
        reranked = pipeline.reranker.rerank(latest_query, candidates, top_k=req.top_k or 4)
        from backend.app.services.temporal_validator import TemporalValidator
        evidence, _ = TemporalValidator.filter_and_rank_evidence(reranked, latest_query)
        case_precedents = pipeline.search_case_law(latest_query, top_k=3, min_rerank_score=0.65)

        # 2. Generate conversational beginner-friendly answer via Groq LLM
        reply, provider, model = pipeline.llm_service.generate_beginner_chat(
            messages=req.messages,
            evidence=evidence,
            model_name=req.model_name,
            case_precedents=case_precedents
        )

        # 3. Format citations from retrieved legal dataset
        citations = []
        for ev in evidence[:4]:
            d = ev.document
            citations.append({
                "act": d.act_name,
                "act_code": d.act_code,
                "section": d.section,
                "title": d.title,
                "temporal_validity": ev.temporal_validity.value if hasattr(ev.temporal_validity, "value") else str(ev.temporal_validity),
                "source_url": d.source_url
            })

        latency = (time.time() - start_t) * 1000.0
        return ChatResponse(
            reply=reply,
            citations=citations,
            evidence=evidence[:4],
            case_precedents=case_precedents,
            provider=provider,
            model=model,
            latency_ms=round(latency, 2)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/llm/status", response_model=LLMStatusResponse)
def get_llm_status():
    pipeline = LegalEvidencePipeline.get_instance()
    status = pipeline.llm_service.check_ollama_status()
    return LLMStatusResponse(**status)

def _run_index_search(bm25_eng, vec_eng, fusion_eng, reranker, query: str, mode: str, top_k: int):
    if not bm25_eng or not vec_eng or not fusion_eng:
        return []
    if mode == "bm25":
        raw = bm25_eng.search(query, top_k=top_k)
        return [ScoredEvidence(document=d, bm25_score=round(s, 4)) for d, s in raw]
    if mode == "vector":
        raw = vec_eng.search(query, top_k=top_k)
        return [ScoredEvidence(document=d, vector_score=round(s, 4)) for d, s in raw]
    if mode == "reranked":
        candidates = fusion_eng.search(query, top_k=30)
        return reranker.rerank(query, candidates, top_k=top_k)
    return fusion_eng.search(query, top_k=top_k)


@router.post("/search", response_model=SearchResponse)
def handle_search(req: SearchRequest):
    pipeline = LegalEvidencePipeline.get_instance()
    start_t = time.time()
    top_k = req.top_k or 10
    mode = req.mode or "hybrid"
    scope = (req.scope or "all").lower()
    try:
        results = []
        if scope in ("all", "statutes"):
            results.extend(_run_index_search(
                pipeline.bm25_engine, pipeline.vector_engine, pipeline.fusion_engine,
                pipeline.reranker, req.query, mode, top_k
            ))
        if scope in ("all", "case_law") and pipeline.case_law_fusion:
            results.extend(_run_index_search(
                pipeline.case_law_bm25, pipeline.case_law_vector, pipeline.case_law_fusion,
                pipeline.reranker, req.query, mode, top_k
            ))

        if scope == "all" and len(results) > top_k:
            results.sort(
                key=lambda r: r.rerank_score or r.hybrid_score or r.vector_score or r.bm25_score or 0.0,
                reverse=True
            )
            results = results[:top_k]

        latency = (time.time() - start_t) * 1000.0
        return SearchResponse(
            query=req.query,
            total_results=len(results),
            results=results,
            latency_ms=round(latency, 2)
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify", response_model=VerificationResponse)
def handle_verify(req: VerificationRequest):
    pipeline = LegalEvidencePipeline.get_instance()
    try:
        dummy_evidence = []
        for i, text in enumerate(req.evidence_texts):
            from backend.app.models.schemas import LegalDocumentChunk
            doc = LegalDocumentChunk(
                document_id=f"VERIFY_DOC_{i}",
                act_name="Statutory Evidence",
                act_code="STATUTE",
                section=f"{i+1}",
                title="Evidence Text",
                text=text,
                source="User Provided",
                source_url="",
                version="Current"
            )
            dummy_evidence.append(ScoredEvidence(document=doc, hybrid_score=1.0))

        full_answer = " ".join(req.claims)
        claims, score, decision = pipeline.verifier.verify_answer(full_answer, dummy_evidence)
        return VerificationResponse(
            verified_claims=claims,
            overall_support_score=score,
            support_decision=decision
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Verification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/evaluate")
def run_evaluation(system_mode: str = "all"):
    runner = BenchmarkRunner()
    try:
        if system_mode == "all":
            summary = runner.run_all_baselines()
            return {"status": "SUCCESS", "message": "All 5 baselines evaluated.", "summary": summary}
        else:
            metrics = runner.evaluate_system(system_mode)
            return {"status": "SUCCESS", "system": system_mode, "metrics": metrics}
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/evaluation/summary")
def get_evaluation_summary():
    summary_path = os.path.join(settings.RESULTS_DIR, "summary_metrics.json")
    if not os.path.exists(summary_path):
        results = {}
        for mode in ["llm_only", "standard_rag", "hybrid_rag", "hybrid_reranked", "proposed"]:
            fpath = os.path.join(settings.RESULTS_DIR, f"{mode}.json")
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    results[mode] = json.load(f)
        if not results:
            return {"status": "NO_EVALUATION_YET", "message": "Evaluation not available yet. Trigger POST /api/evaluate to generate research benchmark metrics."}
        return {"status": "AVAILABLE", "summary": results}
    with open(summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {"status": "AVAILABLE", "summary": data}

@router.get("/sources")
def get_sources_metadata():
    pipeline = LegalEvidencePipeline.get_instance()
    acts_summary = {}
    for doc in pipeline.corpus:
        act = doc.act_name
        if act not in acts_summary:
            acts_summary[act] = {
                "act_code": doc.act_code,
                "sections_count": 0,
                "status": doc.status.value,
                "version": doc.version,
                "effective_from": doc.effective_from,
                "effective_to": doc.effective_to,
                "source": doc.source,
                "source_url": doc.source_url
            }
        acts_summary[act]["sections_count"] += 1

    if pipeline.case_law_corpus:
        unique_cases = len({doc.chapter for doc in pipeline.case_law_corpus if doc.chapter})
        acts_summary["Supreme Court Case Law"] = {
            "act_code": "SC_CASE_LAW",
            "sections_count": len(pipeline.case_law_corpus),
            "status": "IN_FORCE",
            "version": f"{unique_cases} Supreme Court Cases (QA Precedents)",
            "effective_from": "2017-01-01",
            "effective_to": None,
            "source": "Supreme Court of India Case Law QA Corpus",
            "source_url": "https://main.sci.gov.in/judgments"
        }

    return {
        "total_documents": len(pipeline.corpus) + len(pipeline.case_law_corpus),
        "acts": list(acts_summary.values())
    }

@router.get("/health")
def health_check():
    """Return service health along with live corpus and provider readiness metrics."""
    try:
        pipeline = LegalEvidencePipeline.get_instance()
        statutes_count = len(pipeline.corpus)
        case_law_count = len(pipeline.case_law_corpus)
        groq_configured = pipeline.llm_service.groq_client is not None
        corpus_ready = statutes_count > 0
        status = "healthy" if corpus_ready else "degraded"
    except Exception as exc:
        logger.warning(f"Health readiness probe encountered error: {exc}")
        statutes_count = 0
        case_law_count = 0
        groq_configured = bool(
            settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your_groq_api_key_here"
        )
        corpus_ready = False
        status = "degraded"

    return {
        "status": status,
        "service": "Legal Evidence AI",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "corpus_ready": corpus_ready,
        "statutes_count": statutes_count,
        "case_law_count": case_law_count,
        "embedding_model": settings.EMBEDDING_MODEL_NAME,
        "groq_configured": groq_configured,
    }
