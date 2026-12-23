# Legal Evidence AI: Trustworthy Indian Legal Information Retrieval

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB.svg)](https://vitejs.dev/)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black.svg)](https://ollama.com/)
[![Model](https://img.shields.io/badge/Model-Nyaya--3B--v3-orange.svg)](https://huggingface.co/NyayaLabs98/nyaya-3b-v3)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Core Research Question**:
> *"Can temporal validation, evidence verification, and controlled abstention improve the reliability of Indian legal information retrieval compared with conventional LLM and RAG systems?"*

---

## 🏛️ System Overview

**Legal Evidence AI** is an end-to-end, trustworthy legal research platform engineered to eliminate legal hallucinations, audit legislative transitions (such as the historic transition from the **Indian Penal Code 1860** to the **Bharatiya Nyaya Sanhita 2023**), and enforce rigorous evidence verification.

Unlike conventional chatbots, this system integrates:
1. **Hierarchical Indian Statutory Corpus**: Directly parsed from authoritative **India Code** legislative gazettes.
2. **Hybrid Sparse-Dense Search**: BM25 exact legal terminology matching + Sentence-Transformer semantic search with configurable Reciprocal Rank Fusion.
3. **Cross-Encoder Reranker**: Deeply scores passage relevance before synthesis.
4. **Temporal / Version Validity Auditing**: Matches incident dates against statutory enactment and repeal lifespans.
5. **Local Indian Legal Model (`NyayaLabs98/nyaya-3b-v3`)**: Runs locally via **Ollama** (`http://localhost:11434`) for zero cloud data leakage, with automatic fallback to Groq or deterministic synthesis.
6. **Atomic Claim Extraction & NLI Entailment**: Decomposes answers into individual propositions and verifies factual grounding against retrieved statutes.
7. **Calibrated Controlled Abstention**: Refuses to hallucinate when evidence is missing, conflicting, or out-of-scope.
8. **5-Way Scientific Baseline Benchmark**: Empirically compares LLM-Only, Standard RAG, Hybrid RAG, Hybrid+Rerank, and the Proposed system.

---

## 💻 Quick Start Guide

### Step 1: Run `NyayaLabs98/nyaya-3b-v3` in Ollama (Local LLM)

Run the official GGUF model directly on your local computer via Ollama:

```powershell
ollama run hf.co/mradermacher/nyaya-3b-v3-GGUF
```

This starts the local inference server on `http://localhost:11434`.

### Step 2: Start the FastAPI Backend

```powershell
# In terminal 1:
python -m venv venv
.\venv\Scripts\activate   # On Linux/macOS: source venv/bin/activate
pip install -r backend/requirements.txt
python backend/scripts/ingest_documents.py
python backend/scripts/build_index.py
uvicorn backend.app.main:app --port 8000 --reload
```

API is live at `http://localhost:8000` (Swagger docs: `http://localhost:8000/docs`).

### Step 3: Start the Production-Grade React Frontend

```powershell
# In terminal 2:
cd frontend
npm install
npm run dev
```

Open your browser to:
👉 **`http://localhost:5173`**

---

## 🔬 Scientific Architecture Comparison

The platform implements and evaluates 5 distinct architectures:

| Baseline | Architecture Components | Key Vulnerability |
| :--- | :--- | :--- |
| **Baseline 1** | LLM-Only (Zero-Shot) | High hallucination rate, invents non-existent sections |
| **Baseline 2** | Standard RAG (Dense Embeddings only) | Misses exact statutory terms, temporal blindness |
| **Baseline 3** | Hybrid RAG (BM25 + Dense Fusion) | Captures legal keywords, but lacks deep cross-attention |
| **Baseline 4** | Hybrid RAG + Cross-Encoder Reranker | Strong relevance, but fails temporal shifts (IPC vs BNS) |
| **★ Proposed** | **Hybrid + Rerank + Temporal + NLI Verifier + Abstention** | **Zero hallucinations, temporal precision, verifiable citations** |

To execute the automated benchmark evaluation:

```powershell
python backend/scripts/run_experiments.py
```

---

## 📁 Repository Structure

```
legal-evidence-ai/
├── Modelfile                     # Ollama model definition for Nyaya-3B
├── backend/
│   ├── app/
│   │   ├── api/routes.py         # FastAPI endpoints (/query, /search, /llm/status, /eval)
│   │   ├── config.py             # Config & thresholds
│   │   ├── models/schemas.py     # Pydantic data contracts
│   │   ├── retrieval/            # BM25, Vector, Fusion, Cross-Encoder Reranker
│   │   ├── services/             # Pipeline, TemporalValidator, LLMService (Ollama/Groq), Abstention
│   │   └── verification/         # ClaimExtractor & EvidenceVerifier (NLI entailment)
│   ├── scripts/
│   │   ├── ingest_documents.py   # Hierarchical legislative parser
│   │   ├── build_index.py        # Vector & BM25 indexer
│   │   ├── setup_nyaya_ollama.py # Automated Ollama verification script
│   │   └── run_experiments.py    # 5-baseline evaluation runner
│   └── tests/                    # Pytest test suite
├── data/
│   ├── raw/                      # Authoritative India Code acts & Supreme Court QA CSV
│   ├── processed/                # Normalized statutory & case-law chunks with temporal metadata
│   └── evaluation/               # 10-item curated research evaluation dataset
├── frontend/                     # React + TypeScript + Vite + Tailwind CSS
│   ├── src/
│   │   ├── components/           # Navbar, OllamaModal, ClaimVerificationTable, DisclaimerBanner
│   │   ├── pages/                # QueryPage (Studio), EvidencePage, EvaluationDashboardPage, etc.
│   │   └── services/api.ts       # Typed API client
└── docs/                         # Setup guides, architecture reports & methodology
```

---

## ⚖️ Academic Research Notice
*This software is an academic CSE research system designed for legal information retrieval, statutory temporal auditing, and evidence verification. It does NOT constitute legal advice. Always consult an advocate for actionable legal counsel.*
