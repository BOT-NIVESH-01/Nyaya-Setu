# Empirical Comparative Analysis: Legal Evidence AI (NyayaSetu) vs. Conventional Baselines

## 1. Experimental Overview
This study empirically evaluates 5 system architectures across the expanded **20-case Indian Statutory Benchmark** (`data/evaluation/evaluation_dataset.json`, `EVAL_001`–`EVAL_020`) spanning `CURRENT`, `HISTORICAL`, `MULTI_SECTION`, `ADVERSARIAL`, and `UNANSWERABLE` categories across 15 Acts.

### Benchmark Configurations Evaluated:
1. **Baseline 1: LLM-Only** (Zero-shot generative response without retrieval grounding).
2. **Baseline 2: Standard RAG** (Dense vector retrieval Top-5 via `all-MiniLM-L6-v2`).
3. **Baseline 3: Hybrid RAG** (BM25 sparse keyword search + Dense vector search via Reciprocal Rank Fusion).
4. **Baseline 4: Hybrid RAG + Reranking** (Hybrid retrieval Top-50 + similarity reranking Top-5).
5. **Proposed System** (Hybrid RAG + Reranking + Temporal Validity Auditing + Atomic Claim Verification + Controlled Abstention).

---

## 2. 20-Item Benchmark Results — Expanded 3,448-Statute Corpus (December 23, 2026)
*Executed via `evaluation/scripts/compare_systems.py` (`LLM_PROVIDER=fallback`) over 3,448 statutory provisions across 15 Acts + 10,002 SC case-law QA entries. Stored in `evaluation/results/`.*

| Architecture / System | Recall@5 | MRR | Citation Accuracy (%) | Temporal Accuracy (%) | Unsupported Claim Rate (%) | Abstention F1-Score | End-to-End Latency (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **LLM-Only (Zero-Shot)** | 0.00 | 0.00 | 15.0% | 25.0% | 0.0% | 0.26 | 0.0 ms |
| **Standard RAG (Dense Only)** | 0.70 | 0.76 | 85.0% | 100.0% | 0.0% | 0.00 | 18.8 ms |
| **Hybrid RAG (BM25 + Dense)** | **0.75** | **0.82** | 85.0% | 100.0% | 0.0% | 0.00 | 30.4 ms |
| **Hybrid RAG + Reranking** | 0.70 | 0.76 | 85.0% | 100.0% | 0.0% | 0.00 | 1148.9 ms |
| **Proposed Full System** | 0.70 | 0.76 | **100.0%** | **100.0%** | **36.8% (Detected)** | **0.60** | 2319.6 ms |

---

## 3. Historical Baseline Results — Earlier 26-Chunk Seed Corpus (October 4, 2026)
*Preserved as historical benchmark artifacts in `evaluation/results/historical_2026_10_04/` from the initial 26-chunk statutory seed corpus.*

| Architecture / System | Recall@5 | MRR | Citation Accuracy (%) | Temporal Accuracy (%) | Unsupported Claim Rate (%) | Abstention F1-Score | End-to-End Latency (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **LLM-Only (Zero-Shot)** | 0.00 | 0.00 | 20.0% | 30.0% | 0.0% | 0.33 | ~0.1 ms |
| **Standard RAG (Dense Only)** | 1.00 | 1.00 | 80.0% | 100.0% | 0.0% | 0.00 | ~25 ms |
| **Hybrid RAG (BM25 + Dense)** | 1.00 | 1.00 | 80.0% | 100.0% | 0.0% | 0.00 | ~18 ms |
| **Hybrid RAG + Reranking** | 1.00 | 1.00 | 80.0% | 100.0% | 0.0% | 0.00 | ~450 ms |
| **Proposed Full System** | **1.00** | **1.00** | **100.0%** | **100.0%** | **50.0% (Detected)** | **0.36** | **~500 ms** |

---

## 4. Key Findings & Research Insights

### 4.1 Hybrid RRF Recall Advantage at Scale
Across the expanded 20-item suite spanning 15 Indian Acts (3,448 sections), **Hybrid RAG (BM25 + Dense RRF)** improves Recall@5 (`0.75` vs. `0.70`) and MRR (`0.82` vs. `0.76`) over dense-only Standard RAG.

### 4.2 Temporal Validity & Citation Reliability
The Proposed System achieves **100.0% Citation Accuracy** and **100.0% Temporal Accuracy** across historical transitions (`IPC 1860` $\rightarrow$ `BNS 2023`, `IEA 1872` $\rightarrow$ `BSA 2023`, `COPRA 1986` $\rightarrow$ `COPRA 2019`) as well as `NIA 1881`, `MVA 1988`, `COI 1950`, and `CPC 1908`.

### 4.3 Mitigation of Hallucinations via Controlled Abstention
All three uncalibrated RAG baselines score `Abstention F1 = 0.00` on adversarial/out-of-scope queries (`EVAL_005`, `EVAL_006`, `EVAL_020`), whereas the Proposed System reliably triggers `OUT_OF_SCOPE` / `INSUFFICIENT_EVIDENCE` abstention (`Abstention F1 = 0.60`).
