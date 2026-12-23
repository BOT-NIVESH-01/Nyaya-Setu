# System Architecture: Legal Evidence AI (NyayaSetu)

## Component Breakdown
1. **Dual-Corpus Document Ingestion (`backend/app/ingestion/`):** `ingest_public_acts.py` parses 11 public bare-act sources plus curated India Code acts (`3,448` provisions across 15 Acts, stripping `[Context: ...]` noise and repealed stubs); `ingest_case_law.py` parses `10,002` Supreme Court precedent Q&As across `1,211` cases.
2. **Hybrid Retrieval & Crosswalk Engine (`backend/app/retrieval/`):** `BM25Engine` (with `LEGAL_STOPWORDS`) + `VectorEngine` (`all-MiniLM-L6-v2` with SHA-256 `.npy` disk caching) fused via `HybridFusionEngine` (Reciprocal Rank Fusion, `k=60`) and `expand_statutory_crosswalk` (`IPC` $\leftrightarrow$ `BNS`, `CrPC` $\leftrightarrow$ `BNSS`, `IEA` $\leftrightarrow$ `BSA`).
3. **Relevance Reranker (`reranker.py`):** Rescales candidate similarity scores against `RERANK_THRESHOLD=0.10`.
4. **Temporal Validator (`temporal_validator.py`):** Extracts query reference dates and checks `[effective_from, effective_to]` statutory validity spans.
5. **Multi-Provider LLM Engine (`llm_service.py`):** 3-tier routing across local Ollama (`nyaya-3b-v3`), Groq Cloud (`qwen/qwen3.8-27b` / fallback `openai/gpt-oss-120b`), and deterministic grounded synthesis.
6. **Evidence Verifier & Controlled Abstention (`verification/`, `abstention.py`):** Sentence-level claim extraction (isolating legal substance in 4-card output) and multi-threshold abstention (`OUT_OF_SCOPE`, `INSUFFICIENT_EVIDENCE`).
7. **Evaluation & Research Benchmark (`evaluation/`, `benchmark_runner.py`):** 5-baseline comparison over 20 curated queries (`EVAL_001`–`EVAL_020`), preserving October 4 26-chunk historical results in `evaluation/results/historical_2026_10_04/`.
8. **Web Interface & REST API (`backend/app/api/routes.py`, `frontend/`):** FastAPI server + React 18 / TypeScript / Tailwind UI (`QueryPage`, `ChatPage`, `EvidencePage`, `KnowledgeBasePage`, `EvaluationDashboardPage`, `MethodologyPage`).
