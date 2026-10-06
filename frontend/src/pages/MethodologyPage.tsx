import React from 'react';
import { Cpu, Layers, ShieldCheck, Scale, Compass, CheckCircle2 } from 'lucide-react';

export const MethodologyPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      {/* Header */}
      <div className="glass-card rounded-3xl p-6 sm:p-8 shadow-card-elevated border border-white/10">
        <h1 className="text-3xl font-extrabold text-white tracking-tight font-sans mb-3 flex items-center gap-3">
          <Cpu className="w-7 h-7 text-amber-400" />
          Research Methodology & Architecture
        </h1>
        <p className="text-sm text-slate-300 leading-relaxed font-sans">
          This project investigates whether augmenting legal retrieval with <strong>temporal validity auditing</strong>, <strong>claim-level natural language inference (NLI)</strong>, and <strong>calibrated controlled abstention</strong> significantly enhances reliability in statutory legal question-answering over standard RAG and LLM baselines.
        </p>
      </div>

      {/* Pipeline & Mathematical Formulations */}
      <div className="glass-card rounded-3xl p-6 sm:p-8 shadow-card-elevated border border-white/10 space-y-6">
        <h2 className="text-lg font-bold text-white flex items-center gap-2 border-b border-white/10 pb-3">
          <Layers className="w-5 h-5 text-amber-400" />
          Mathematical Formulations & Decision Logic
        </h2>

        <div className="space-y-4 text-xs text-slate-300 leading-relaxed">
          <div className="p-5 bg-slate-950/80 rounded-2xl border border-white/5">
            <h3 className="font-bold text-sm text-amber-300 mb-1.5">1. Reciprocal Rank Fusion (RRF)</h3>
            <p className="text-slate-400 mb-2">Fuses sparse BM25 terminology matches with dense sentence-transformer embeddings:</p>
            <code className="block bg-slate-900 text-amber-400 p-3 rounded-xl font-mono text-xs border border-white/5">
              S_RRF(d) = [w_bm25 / (60 + R_BM25(d))] + [w_dense / (60 + R_dense(d))]
            </code>
          </div>

          <div className="p-5 bg-slate-950/80 rounded-2xl border border-white/5">
            <h3 className="font-bold text-sm text-amber-300 mb-1.5">2. Statutory Temporal Validity Window</h3>
            <p className="text-slate-400 mb-2">Audits query reference timestamp T_q against statutory validity lifespan [T_start, T_end]:</p>
            <code className="block bg-slate-900 text-amber-400 p-3 rounded-xl font-mono text-xs border border-white/5">
              VALID if T_start &lt;= T_q &lt;= T_end; SUPERSEDED if T_q &gt; T_end with successor statute.
            </code>
          </div>

          <div className="p-5 bg-slate-950/80 rounded-2xl border border-white/5">
            <h3 className="font-bold text-sm text-amber-300 mb-1.5">3. Claim Extraction & NLI Entailment Scoring</h3>
            <p className="text-slate-400 mb-2">Decomposes LLM answer A into propositions C = &#123;c_1, ..., c_m&#125; and computes entailment support against top evidence E:</p>
            <code className="block bg-slate-900 text-amber-400 p-3 rounded-xl font-mono text-xs border border-white/5">
              SupportScore(A, E) = (1 / |C|) * sum(1[P(Entail | c_i, E) &gt;= 0.65])
            </code>
          </div>

          <div className="p-5 bg-slate-950/80 rounded-2xl border border-white/5">
            <h3 className="font-bold text-sm text-amber-300 mb-1.5">4. Controlled Abstention Multi-Threshold Rule</h3>
            <p className="text-slate-400 mb-2">Prevents hallucinations on adversarial / unanswerable queries:</p>
            <code className="block bg-slate-900 text-amber-400 p-3 rounded-xl font-mono text-xs border border-white/5">
              ABSTAIN if SupportScore &lt; 0.60 or max(RerankScore) &lt; 0.10 or OutOfScope
            </code>
          </div>
        </div>
      </div>

      {/* Ethics & Grounding */}
      <div className="glass-card bg-amber-950/20 border-amber-500/30 rounded-3xl p-6 sm:p-8 text-xs text-amber-200 leading-relaxed shadow-card-elevated">
        <h3 className="font-bold text-base text-amber-300 mb-2 flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-amber-400" />
          Academic & Ethical Grounding
        </h3>
        <p className="text-slate-300">
          All statutory corpora in this repository are derived strictly from public authoritative government repositories (India Code). No fictional provisions or hallucinated citations are admitted into the knowledge base.
        </p>
      </div>
    </div>
  );
};
