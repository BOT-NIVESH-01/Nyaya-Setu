# Legal Evidence AI Benchmark Dataset Specification

## 1. Benchmark Evaluation Dataset (`data/evaluation/evaluation_dataset.json`)
Contains **20 curated ground-truth queries (`EVAL_001`–`EVAL_020`)** across 15 Indian Acts and out-of-scope adversarial probes.

Each evaluation benchmark item adheres to the JSON schema:
- `id`: string (`EVAL_001`..`EVAL_020`)
- `query`: string
- `category`: `CURRENT | HISTORICAL | MULTI_SECTION | ADVERSARIAL | UNANSWERABLE`
- `query_date`: ISO date (`YYYY-MM-DD`) or `null`
- `expected_act`: string or `null`
- `expected_sections`: list of strings
- `supporting_evidence`: list of text excerpts
- `answerable`: boolean
- `difficulty`: `EASY | MEDIUM | HARD`
- `notes`: string

## 2. Dual-Corpus Knowledge Base
- **Statutory Corpus (`data/processed/legal_corpus.json`):** 3,448 clean provisions across 15 Acts (`BNS`, `BNSS`, `BSA`, `IPC`, `CrPC`, `IEA`, `COI`, `CPC`, `NIA`, `MVA`, `IDA`, `IT_ACT`, `COPRA_2019`, `COPRA_1986`, `DPDP_ACT`).
- **Supreme Court Case-Law Corpus (`data/processed/case_law_corpus.json`):** 10,002 precedent Q&As spanning 1,211 Supreme Court judgments.
\n

## 3. Disk Embedding Cache & Upstream Attribution
- **Embedding Cache (`data/processed/cache/`):** `VectorEngine` stores normalized `(N, 384)` `.npy` embedding matrices paired with SHA-256 metadata (`*_meta.json`) keyed on `(model_name, count, document_ids, texts)`. Any edit to a corpus invalidates and recomputes its cache automatically. Rebuild both caches via `python backend/scripts/build_index.py`.
- **Upstream Sources & Attribution:**
  - `BNS`, `BNSS`, `BSA`: `GSMS-B/indian-legal-sections-bns-bnss-bsa-2023` (Apache-2.0) & India Code legislative texts.
  - `IPC`, `CrPC`, `IEA`, `COI`, `CPC`, `NIA`, `MVA`, `IDA`: `civictech-India` open JSON compilations derived from official Indian statutory texts / India Code (`indiacode.nic.in`).
  - `IT_ACT`, `COPRA_2019`, `COPRA_1986`, `DPDP_ACT`: India Code statutory extracts.
  - `SC_CASE_LAW`: `data/raw/legal_qa.csv` (`10,002` public Supreme Court / Tribunal Q&A records).
