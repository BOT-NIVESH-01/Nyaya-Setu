import React, { useState, useEffect } from 'react';
import { getSources } from '../services/api';
import { SourcesResponse } from '../types';
import { Database, ExternalLink, ShieldCheck } from 'lucide-react';

export const KnowledgeBasePage: React.FC = () => {
  const [sources, setSources] = useState<SourcesResponse | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await getSources();
        setSources(res);
      } catch (err) {
        console.error(err);
      }
    };
    load();
  }, []);

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="text-center max-w-3xl mx-auto mb-8">
        <h1 className="text-3xl font-extrabold text-white tracking-tight font-sans">
          Authoritative Indian <span className="gradient-text-gold">Legal Knowledge Base</span>
        </h1>
        <p className="mt-2 text-xs sm:text-sm text-slate-400 font-sans leading-relaxed">
          Curated directly from <strong>India Code</strong> (Ministry of Law and Justice, Govt. of India) and <strong>Supreme Court of India</strong> case-law precedents.
        </p>
        {sources && (
          <div className="mt-4 inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs font-mono">
            <Database className="w-3.5 h-3.5" />
            <span>Total Indexed Documents: <strong>{sources.total_documents.toLocaleString()}</strong></span>
          </div>
        )}
      </div>

      {sources && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {sources.acts.map((act, idx) => {
            const isCaseLaw = act.act_code === 'SC_CASE_LAW';
            return (
              <div key={idx} className="glass-card rounded-3xl p-6 border border-white/10 shadow-card-elevated flex flex-col justify-between hover:border-amber-500/30 transition-all">
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="font-mono text-xs bg-amber-500/20 text-amber-300 border border-amber-500/30 px-3 py-1 rounded-lg font-extrabold">
                      {act.act_code}
                    </span>
                    <span className={`text-xs px-3 py-1 rounded-full font-bold font-mono ${
                      act.status === 'IN_FORCE'
                        ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                        : 'bg-amber-500/15 text-amber-300 border border-amber-500/30'
                    }`}>
                      {act.status}
                    </span>
                  </div>

                  <h3 className="font-extrabold text-lg text-white mb-1.5">
                    {isCaseLaw ? 'Supreme Court Case-Law QA Corpus' : `${act.act_code} Statutory Corpus`}
                  </h3>
                  <p className="text-xs text-slate-400 mb-4 font-serif">{act.source}</p>

                  <div className="bg-slate-950/80 p-4 rounded-2xl border border-white/5 text-xs text-slate-300 space-y-2 font-mono">
                    <div className="flex justify-between">
                      <span className="text-slate-500">Indexed Entries:</span>
                      <strong className="text-amber-300">
                        {act.sections_count.toLocaleString()} {isCaseLaw ? 'QA Precedents' : 'Sections'}
                      </strong>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500">{isCaseLaw ? 'Coverage:' : 'Enactment Version:'}</span>
                      <strong className="text-white">{act.version}</strong>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-500">Temporal Validity:</span>
                      <strong className="text-slate-200">{act.effective_from || 'N/A'} to {act.effective_to || 'In Force'}</strong>
                    </div>
                  </div>
                </div>

                <div className="mt-5 pt-4 border-t border-white/5 flex items-center justify-between text-xs">
                  <span className="text-slate-500 flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                    {isCaseLaw ? 'Supreme Court QA Verified' : 'India Code Verified'}
                  </span>
                  <a
                    href={act.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-amber-400 hover:text-amber-300 font-bold flex items-center gap-1.5"
                  >
                    <span>{isCaseLaw ? 'SCI Judgments' : 'Official Gazette Handle'}</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
