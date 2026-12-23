# Methodology: Trustworthy Indian Legal Information Retrieval

## 1. Abstract
Legal question-answering systems deployed in statutory jurisdictions require rigorous factual grounding, strict temporal precision, and the capability to abstain when statutory evidence is insufficient. This work introduces **Legal Evidence AI**, an integrated framework combining:
1. Section-aware statutory chunking preserving hierarchical legislative structure and enactment/repeal metadata.
2. Hybrid Sparse-Dense Retrieval combining BM25 term weighting and dense sentence-transformer representations via Reciprocal Rank Fusion (RRF).
3. Cross-Encoder contextual reranking to maximize evidence density.
4. Temporal and legal version validation that aligns query reference dates with statutory lifespans [T_start, T_end].
5. Atomic claim extraction and Natural Language Inference (NLI) evidence verification.
6. A calibrated multi-threshold controlled abstention decision rule.

## 2. Mathematical Formulations

### 2.1 Hybrid Score Fusion (Reciprocal Rank Fusion)
For a candidate passage d in D, the hybrid score S_RRF(d) across BM25 rank R_BM25(d) and dense vector rank R_dense(d) is:
S_RRF(d) = w_bm25 / (k + R_BM25(d)) + w_dense / (k + R_dense(d))
where k=60 is the smoothing constant, and w_bm25 + w_dense = 1.0.

### 2.2 Cross-Encoder Reranking
Top-N candidates from hybrid retrieval are scored via cross-encoder f_CE(q, d):
S_CE(d) = sigmoid(f_CE(q, d))
Passages with S_CE(d) < tau_rerank are filtered out.

### 2.3 Temporal Validity Rule
Given a query timestamp T_q and passage temporal span [T_start, T_end]:
- VALID: T_start <= T_q <= T_end
- SUPERSEDED: T_q > T_end and superseded_by(d) is present
- PRE_ENACTMENT: T_q < T_start
- UNDETERMINED: T_q is unspecified

### 2.4 Atomic Claim Verification & Support Score
The generated answer $A$ is decomposed into atomic claims $C = \{c_1, c_2, \dots, c_m\}$ (when formatted in the 4-section citizen structure, substantive legal claims from *In Plain English* and *Applicable Indian Laws & Sections* are isolated prior to verification). For each claim $c_i$ and top evidence passages $E = \{e_1, \dots, e_K\}$:
- `Sim(c_i, E) = max_{e in E} dot(embed(c_i), embed(e))` using `all-MiniLM-L6-v2`
- `SupportScore(A, E) = (1 / |C|) * sum_{i=1}^{|C|} 1[Sim(c_i, E) >= tau_entail]` (`tau_entail = 0.65`)

### 2.5 Controlled Abstention Decision Rule
The decision D(A, E, T_q) is formulated as:
- SUPPORTED: SupportScore >= tau_supp and for all i, P(Contra | c_i, E) < tau_contra
- PARTIALLY_SUPPORTED: tau_abstain <= SupportScore < tau_supp
- CONFLICTING_EVIDENCE: exists i, P(Contra | c_i, E) >= tau_contra
- INSUFFICIENT_EVIDENCE: |E| == 0 or SupportScore < tau_abstain
- OUT_OF_SCOPE: max_d S_CE(d) < tau_scope

## 3. Comparative Baseline Framework
Five systems are evaluated under identical benchmark queries:
1. B1: LLM-Only (Direct generative query without retrieval)
2. B2: Standard RAG (Dense retrieval Top-5 + generation)
3. B3: Hybrid RAG (BM25 + Dense RRF Top-5 + generation)
4. B4: Hybrid RAG + Reranking (Hybrid Top-50 + Cross-Encoder Top-5 + generation)
5. Proposed System (Hybrid + Rerank + Temporal Validation + Verification + Controlled Abstention)\n