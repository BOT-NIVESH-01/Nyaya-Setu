# Legal Evidence AI: Complete Installation, Setup & Model Guide

Welcome to the **Legal Evidence AI** research platform — a trustworthy Indian legal information retrieval and question-answering system combining Hybrid Sparse-Dense Retrieval, Cross-Encoder Reranking, Temporal Validity Auditing, Atomic Claim Verification, and Calibrated Controlled Abstention.

This guide provides instructions to run the system locally from a clean installation with zero errors, including instructions for running the fine-tuned Indian legal model **`NyayaLabs98/nyaya-3b-v3`** locally via **Ollama**.

---

## 📋 System Prerequisites

| Component | Minimum | Recommended | Notes |
| :--- | :--- | :--- | :--- |
| **OS** | Windows 10/11, macOS, Linux | Windows 11 / Ubuntu 22.04 | Tested on Windows 11 |
| **Python** | 3.10+ | Python 3.11 or 3.12 | Uses PyTorch, Sentence-Transformers, FastAPI |
| **Node.js** | 18.0+ | Node.js 20 LTS | Vite + React + Tailwind CSS |
| **Ollama** | 0.3.0+ | 0.4.0+ (Installed on Host) | For local offline execution of `Nyaya-3B` |
| **RAM** | 8 GB | 16 GB+ | 3.1B GGUF requires ~3.5 GB RAM |
| **Optional GPU** | CPU-only supported | NVIDIA GPU / Apple Silicon | Auto-detected by Ollama and PyTorch |

---

## 🚀 Part 1: Running `NyayaLabs98/nyaya-3b-v3` in Ollama

The project supports **`NyayaLabs98/nyaya-3b-v3`**, an open-weights Indian legal language model fine-tuned on the **Indian Penal Code (IPC)**, **Bharatiya Nyaya Sanhita (BNS)**, **Code of Criminal Procedure (CrPC)**, **Bharatiya Nagarik Suraksha Sanhita (BNSS)**, and the **Information Technology Act (IT Act)**.

### Option A: One-Command Ollama Pull (Recommended)

Ollama natively supports downloading and running Hugging Face GGUF models directly. Open PowerShell or Terminal and execute:

```powershell
ollama run hf.co/mradermacher/nyaya-3b-v3-GGUF
```

This downloads the quantified GGUF model directly into your local Ollama library and starts the Ollama inference server on `http://localhost:11434`.

### Option B: Using the Project's Modelfile

A custom `Modelfile` is included in the project root:

```bash
# 1. From the project root:
ollama create nyaya-3b-v3 -f Modelfile

# 2. Run the newly created model:
ollama run nyaya-3b-v3
```

### Option C: Verification Script

To verify that Ollama is running and test communication with the model:

```bash
python backend/scripts/setup_nyaya_ollama.py
```

*Note: If Ollama is not yet running on your computer, the backend automatically falls back to Groq Cloud (if `GROQ_API_KEY` is provided) or deterministic statutory synthesis, so the app will never crash.*

---

## 🛠️ Part 2: Backend Setup

### 1. Create and Activate Virtual Environment

```powershell
cd legal-evidence-ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (cmd):
.\venv\Scripts\activate.bat
# Linux / macOS:
source venv/bin/activate
```

### 2. Install Dependencies

```powershell
pip install -r backend/requirements.txt
```

### 3. Configure Environment Variables

Copy the example `.env` file:

```powershell
cp .env.example .env
```

Review or modify `.env`:
```ini
# Model Providers
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=nyaya-3b-v3

# Optional Cloud Fallback (Free tier at https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Retrieval & Fusion Calibration
BM25_WEIGHT=0.5
VECTOR_WEIGHT=0.5
TOP_K_RETRIEVAL=50
TOP_K_RERANK=5

# Thresholds
RERANK_THRESHOLD=0.10
ENTAILMENT_THRESHOLD=0.65
ABSTENTION_THRESHOLD=0.60
```

### 4. Build Indexes and Verify Statutory Corpus

The authoritative statutory corpus is included under `data/raw/` and processed under `data/processed/legal_corpus.json`.

```powershell
# Ingest official legislative texts
python backend/scripts/ingest_documents.py

# Build BM25 and dense vector index
python backend/scripts/build_index.py
```

### 5. Launch Backend Server

```powershell
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

The FastAPI backend will be live at:
- API Base: `http://127.0.0.1:8000`
- Swagger Docs: `http://127.0.0.1:8000/docs`
- Engine Health: `http://127.0.0.1:8000/api/llm/status`

---

## 🎨 Part 3: Frontend Setup

Open a separate terminal window:

```powershell
cd legal-evidence-ai/frontend

# Install frontend dependencies
npm install

# Start Vite development server
npm run dev
```

The React + TypeScript application will open at:
👉 **`http://localhost:5173`**

### Building for Production

To create an optimized production build:
```powershell
npm run build
```

The output bundle will be generated in `frontend/dist/`.

---

## 🧪 Part 4: Running Test Suite & Evaluation

### Run Unit & Integration Tests

```powershell
# Run all tests
python -m pytest backend/tests -v

# Run temporal validator tests
python -m pytest backend/tests/test_temporal.py -v

# Run abstention engine tests
python -m pytest backend/tests/test_abstention.py -v

# Run hybrid retrieval tests
python -m pytest backend/tests/test_retrieval.py -v

# Run claim verification tests
python -m pytest backend/tests/test_verification.py -v
```

### Run 5-Way Baseline Research Evaluation

To benchmark all 5 system architectures across the research dataset:

```powershell
python backend/scripts/run_eval.py
```

Evaluation compares:
1. **Baseline 1: LLM-Only** (Zero-shot direct generation)
2. **Baseline 2: Standard RAG** (Dense semantic retrieval only)
3. **Baseline 3: Hybrid RAG** (BM25 + Dense fusion)
4. **Baseline 4: Hybrid RAG + Reranking** (Cross-encoder reranked)
5. **Proposed System**: Hybrid RAG + Reranking + Temporal Auditing + NLI Verification + Controlled Abstention

Results and comparison metrics (Precision@K, MRR, Temporal Accuracy, Hallucination Rate, Abstention Reliability) are output to `evaluation/results/benchmark_report.json` and visualized live in the frontend's **Evaluation Benchmarks** tab.

---

## 💡 Troubleshooting

### 1. Ollama Connection Error
- **Symptom**: Frontend shows "Groq / Deterministic" instead of "Nyaya-3B".
- **Fix**: Open Terminal and run `ollama serve` or start the Ollama desktop app. Ensure `http://localhost:11434` is reachable. Click the **Setup** button in the top navigation bar to test the connection.

### 2. Port Conflict on 8000 or 5173
- **Fix**: Launch uvicorn on another port: `uvicorn backend.app.main:app --port 8001` and update `VITE_API_BASE_URL` in `frontend/.env` to `http://localhost:8001`.

### 3. Out of Memory on Low-Spec PC
- **Fix**: The default embedding model `all-MiniLM-L6-v2` only requires ~100MB of RAM. If running on low memory, Ollama automatically offloads quantizations to system RAM if no discrete GPU is found.
