import React, { useState, useEffect } from 'react';
import { searchEvidence } from '../services/api';
import { ScoredEvidence } from '../types';
import { BookOpen, Search, ExternalLink, Filter, Layers, Copy, Check, Sparkles } from 'lucide-react';

export const EvidencePage: React.FC = () => {
  const [query, setQuery] = useState('theft criminal trespass personation computer cheating');
  const [mode, setMode] = useState('hybrid');
  const [scope, setScope] = useState('all');
  const [actFilter, setActFilter] = useState('ALL');
  const [results, setResults] = useState<ScoredEvidence[]>([]);
  const [loading, setLoading] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      const res = await searchEvidence(query, mode, 20, scope);
      setResults(res.results);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleSearch();
  }, [scope]);

  const handleCopy = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const filteredResults = actFilter === 'ALL'
    ? results
    : results.filter(r => r.document.act_code === actFilter);

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="text-center max-w-3xl mx-auto mb-8">
        <h1 className="text-3xl font-extrabold text-white tracking-tight font-sans">
          Statutory &amp; Precedent <span className="gradient-text-gold">Evidence Browser</span>
        </h1>
        <p className="mt-2 text-xs sm:text-sm text-slate-400 font-sans leading-relaxed">
          Inspect BM25 sparse scores, dense semantic similarity embeddings, and rerank scores across both India Code Statutes and 10,002 Supreme Court Case-Law QA precedents.
        </p>
      </div>

      {/* Search & Filter Card */}
      <div className="glass-card rounded-3xl p-6 shadow-card-elevated mb-8 border border-white/10">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3 mb-4">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search legal provisions, Supreme Court case names, or section titles..."
              className="w-full pl-10 pr-4 py-3 glass-input rounded-xl text-xs sm:text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-amber-500/50"
            />
          </div>

          <div className="flex flex-wrap gap-2">
            <select
              value={scope}
              onChange={(e) => setScope(e.target.value)}
              className="px-3 py-3 glass-input rounded-xl text-xs font-semibold text-slate-200 focus:outline-none"
            >
              <option value="all" className="bg-slate-900">All Sources (Statutes + SC Cases)</option>
              <option value="statutes" className="bg-slate-900">Indian Statutes Only</option>
              <option value="case_law" className="bg-slate-900">SC Case Law (10,002 QA)</option>
            </select>

            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="px-3 py-3 glass-input rounded-xl text-xs font-semibold text-slate-200 focus:outline-none"
            >
              <option value="hybrid" className="bg-slate-900">Hybrid Fusion (RRF)</option>
              <option value="reranked" className="bg-slate-900">Cross-Encoder Reranked</option>
              <option value="bm25" className="bg-slate-900">BM25 Sparse Only</option>
              <option value="vector" className="bg-slate-900">Dense Vector Only</option>
            </select>

            <button
              type="submit"
              disabled={loading}
              className="bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold px-6 py-3 rounded-xl text-xs transition-colors shadow-glow-gold"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>

        {/* Act Filter Pills */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-white/5">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-2 flex items-center gap-1">
            <Filter className="w-3 h-3 text-amber-400" />
            Filter Source:
          </span>
          {['ALL', 'BNS', 'BNSS', 'BSA', 'IPC', 'CrPC', 'IEA', 'COI', 'CPC', 'NIA', 'MVA', 'IDA', 'IT_ACT', 'COPRA_2019', 'DPDP_ACT', 'SC_CASE_LAW'].map((act) => (
            <button
              key={act}
              type="button"
              onClick={() => setActFilter(act)}
              className={`px-3 py-1 rounded-lg text-xs font-mono font-medium transition-all ${
                actFilter === act
                  ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40 shadow-glow-gold'
                  : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-white/5'
              }`}
            >
              {act}
            </button>
          ))}
        </div>
      </div>

      {/* Results List */}
      <div className="space-y-4">
        {filteredResults.map((ev, idx) => {
          const doc = ev.document;
          const isCaseLaw = doc.act_code === 'SC_CASE_LAW';
          return (
            <div
              key={doc.document_id}
              className="glass-card rounded-2xl p-6 border border-white/10 hover:border-amber-500/30 transition-all shadow-card-elevated"
            >
              <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-white/10">
                <div className="flex items-center gap-3">
                  <span className="font-mono text-xs bg-slate-900 text-amber-400 font-extrabold px-3 py-1 rounded-lg border border-amber-500/20">
                    Rank #{idx + 1}
                  </span>
                  <div>
                    <h3 className="font-bold text-sm sm:text-base text-white">
                      {isCaseLaw
                        ? `${doc.title}`
                        : `${doc.act_name} (${doc.act_code}) — Section ${doc.section}: ${doc.title}`}
                    </h3>
                    <span className="text-xs text-slate-400 font-serif italic">
                      {isCaseLaw ? `Supreme Court Precedent • ${doc.section} • ${doc.chapter || ''}` : (doc.chapter || '')}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-3 font-mono text-xs">
                  {ev.hybrid_score !== undefined && (
                    <span className="bg-amber-500/10 text-amber-300 border border-amber-500/20 px-2.5 py-1 rounded-lg">
                      RRF: <strong>{ev.hybrid_score}</strong>
                    </span>
                  )}
                  {ev.rerank_score !== undefined && (
                    <span className="bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 px-2.5 py-1 rounded-lg">
                      Rerank: <strong>{ev.rerank_score}</strong>
                    </span>
                  )}
                  {ev.bm25_score !== undefined && (
                    <span className="text-slate-400">BM25: {ev.bm25_score}</span>
                  )}
                  {ev.vector_score !== undefined && (
                    <span className="text-slate-400">Dense: {ev.vector_score}</span>
                  )}
                </div>
              </div>

              <div className="mt-4 p-4 rounded-xl bg-slate-950/70 border border-white/5 text-slate-200 font-serif text-sm leading-relaxed">
                "{doc.text}"
              </div>

              <div className="mt-4 pt-3 border-t border-white/5 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-400 font-mono">
                <div className="flex flex-wrap items-center gap-3">
                  <span>{isCaseLaw ? 'Judgment:' : 'Enacted:'} <strong className="text-slate-300">{doc.effective_from || 'N/A'}</strong></span>
                  {!isCaseLaw && <span>Repealed: <strong className="text-slate-300">{doc.effective_to || 'In Force'}</strong></span>}
                  <span className={`px-2 py-0.5 rounded-md font-semibold ${
                    doc.status === 'IN_FORCE'
                      ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                      : 'bg-amber-500/15 text-amber-300 border border-amber-500/30'
                  }`}>
                    {doc.status}
                  </span>
                  {doc.superseded_by && <span>Successor: <strong className="text-amber-300">{doc.superseded_by}</strong></span>}
                </div>

                <div className="flex items-center gap-2 font-sans">
                  <button
                    onClick={() => handleCopy(doc.text, doc.document_id)}
                    className="text-xs text-slate-400 hover:text-white flex items-center gap-1 bg-slate-900 px-2.5 py-1 rounded-lg border border-white/10"
                  >
                    {copiedId === doc.document_id ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    <span>{copiedId === doc.document_id ? 'Copied' : 'Copy Text'}</span>
                  </button>
                  <a
                    href={doc.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-amber-400 hover:text-amber-300 font-semibold flex items-center gap-1 bg-amber-500/10 px-3 py-1 rounded-lg border border-amber-500/20"
                  >
                    <span>{isCaseLaw ? 'SCI Judgments' : 'India Code'}</span>
                    <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
