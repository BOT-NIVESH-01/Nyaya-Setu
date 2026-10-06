import React, { useState } from 'react';
import { AtomicClaim } from '../types';
import { CheckCircle2, XCircle, HelpCircle, Copy, Check, Info } from 'lucide-react';

interface Props {
  claims: AtomicClaim[];
}

export const ClaimVerificationTable: React.FC<Props> = ({ claims }) => {
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  if (!claims || claims.length === 0) return null;

  const handleCopy = (text: string, idx: number) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  const supportedCount = claims.filter(c => c.status === 'SUPPORTED').length;
  const supportRate = ((supportedCount / claims.length) * 100).toFixed(0);

  return (
    <div className="mt-6 glass-card rounded-2xl overflow-hidden border border-white/10 shadow-card-elevated">
      {/* Header */}
      <div className="px-6 py-4 bg-slate-900/80 border-b border-white/10 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="p-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
            <CheckCircle2 className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <span>Claim-Level NLI Evidence Verification Matrix</span>
              <span className="text-xs font-mono font-normal text-slate-400 bg-slate-800/80 px-2 py-0.5 rounded-md">
                {claims.length} Propositions Analyzed
              </span>
            </h3>
            <p className="text-[11px] text-slate-400">
              Each generated statement is verified for textual entailment against retrieved statutory passages.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs font-mono bg-slate-950 px-3 py-1.5 rounded-xl border border-white/10">
          <span className="text-slate-400">Entailment Rate:</span>
          <span className={`font-bold ${Number(supportRate) >= 80 ? 'text-emerald-400' : 'text-amber-400'}`}>
            {supportRate}% ({supportedCount}/{claims.length})
          </span>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-slate-950/60 text-slate-400 font-semibold uppercase tracking-wider text-[10px] border-b border-white/5">
            <tr>
              <th className="px-5 py-3 w-12">#</th>
              <th className="px-5 py-3">Extracted Legal Proposition</th>
              <th className="px-5 py-3 w-40">NLI Status</th>
              <th className="px-5 py-3 w-36">Entailment Score</th>
              <th className="px-5 py-3">Supporting Statutory Source</th>
              <th className="px-4 py-3 w-16 text-center">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {claims.map((c, i) => (
              <tr key={i} className="hover:bg-slate-900/50 transition-colors">
                <td className="px-5 py-3.5 font-mono text-slate-500 font-medium">{i + 1}</td>
                <td className="px-5 py-3.5 font-medium text-slate-100 max-w-md leading-relaxed">
                  {c.claim}
                </td>
                <td className="px-5 py-3.5">
                  {c.status === 'SUPPORTED' ? (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                      SUPPORTED
                    </span>
                  ) : c.status === 'CONTRADICTED' ? (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold bg-rose-500/10 text-rose-400 border border-rose-500/30">
                      <XCircle className="w-3.5 h-3.5 text-rose-400" />
                      CONTRADICTED
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold bg-amber-500/10 text-amber-300 border border-amber-500/30">
                      <HelpCircle className="w-3.5 h-3.5 text-amber-400" />
                      UNSUPPORTED
                    </span>
                  )}
                </td>
                <td className="px-5 py-3.5 font-mono">
                  <div className="flex items-center gap-2">
                    <div className="w-20 bg-slate-800 rounded-full h-2 overflow-hidden">
                      <div
                        className={`h-full transition-all duration-500 ${
                          c.score >= 0.65 ? 'bg-emerald-500' : c.score >= 0.40 ? 'bg-amber-500' : 'bg-rose-500'
                        }`}
                        style={{ width: `${Math.min(100, Math.round(c.score * 100))}%` }}
                      />
                    </div>
                    <span className="text-[11px] font-semibold text-slate-200">
                      {(c.score * 100).toFixed(1)}%
                    </span>
                  </div>
                </td>
                <td className="px-5 py-3.5 font-mono text-[11px] text-slate-400">
                  {c.explanation ? (
                    <span className="text-slate-300">{c.explanation}</span>
                  ) : (
                    <span className="text-slate-500 italic">No direct section reference</span>
                  )}
                </td>
                <td className="px-4 py-3.5 text-center">
                  <button
                    onClick={() => handleCopy(c.claim, i)}
                    title="Copy Proposition"
                    className="p-1.5 text-slate-400 hover:text-amber-300 hover:bg-slate-800 rounded-lg transition-colors"
                  >
                    {copiedIdx === i ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
