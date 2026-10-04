# System Architecture: Legal Evidence AI

## Component Breakdown
1. Document Ingestion Subsystem: Ingests official India Code legislation, preserving Act -> Chapter -> Section -> Subsection hierarchies and timestamps.
2. Hybrid Retrieval Engine: BM25 Term Matching + Dense Vector Search (Sentence Transformers) + Reciprocal Rank Fusion.
3. Cross-Encoder Reranker: Deep relevance scoring.
4. Temporal Validator: Query date extraction and statute validity window checking.
5. Answer Generation & Claim Extraction: Modular LLM service interface supporting Groq.
6. Evidence Verifier: Entailment, Contradiction, and Neutral classification.
7. Controlled Abstention Engine: Multi-threshold decision matrix preventing unsupported hallucinated outputs.
8. Research API & Dashboard: FastAPI endpoints and React/TypeScript/Tailwind UI.\n