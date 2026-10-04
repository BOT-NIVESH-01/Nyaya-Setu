# Legal Evidence AI: Implementation Plan

## 1. Project Overview & Research Motivation
Conventional Large Language Model (LLM) and standard Retrieval-Augmented Generation (RAG) systems suffer from major failure modes in specialized legal contexts:
1. **Temporal Hallucinations**: Applying repealed laws to current events or newly enacted statutes to historical disputes (e.g., confusing the Indian Penal Code 1860 with the Bharatiya Nyaya Sanhita 2023).
2. **Unsupported Legal Claims**: Generating plausible-sounding legal statements that cannot be attributed to statutory provisions.
3. **Overconfident Inferences without Grounds**: Attempting to answer unanswerable, fictional, or ambiguous legal queries rather than exercising controlled abstention.

This research project builds and evaluates **Legal Evidence AI**, an end-to-end framework implementing:
- Section-aware hierarchical legal chunking
- Hybrid sparse-dense retrieval (BM25 + Dense Sentence Transformers) with Rank Fusion
- Cross-Encoder relevance reranking
- Statutory temporal validation (validity span [T_start, T_end], repeal/superseded tracking)
- Atomic claim extraction and evidence verification (entailment/support scoring)
- Calibrated controlled abstention layer
- Transparent legal citations and research-grade baseline comparative evaluation.\n