import React, { useState } from 'react';
import { submitLegalQuery } from '../services/api';
import { QueryResponse } from '../types';
import { DisclaimerBanner } from '../components/DisclaimerBanner';
import { ClaimVerificationTable } from '../components/ClaimVerificationTable';
import { FormattedLegalAnswer } from '../components/FormattedLegalAnswer';
import { 
  Search, Calendar, Sparkles, CheckCircle2, AlertTriangle, 
  XOctagon, Clock, BookOpen, ExternalLink, ChevronDown, 
  ChevronUp, Copy, Check, Download, Layers, ShieldCheck, 
  SlidersHorizontal, RotateCcw, Cpu, FileText, ArrowUpRight
} from 'lucide-react';

interface QueryPageProps {
  onOpenOllamaModal?: () => void;
}

export const QueryPage: React.FC<QueryPageProps> = ({ onOpenOllamaModal }) => {
  const [query, setQuery] = useState('');
  const [queryDate, setQueryDate] = useState('');
  const [systemMode, setSystemMode] = useState('proposed');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [activeResultTab, setActiveResultTab] = useState<'answer' | 'provisions' | 'verification' | 'evidence'>('answer');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [expandedEvidence, setExpandedEvidence] = useState<Record<string, boolean>>({});
  const [copiedAnswer, setCopiedAnswer] = useState(false);

  const curatedScenarios = [
    {
      title: 'Digital Arrest & UPI Scam (2024)',
      category: 'Cyber Fraud',
      query: 'I received a fake video call from someone pretending to be a police officer who threatened me with digital arrest and cheated me of 50,000 rupees via UPI. What sections of the IT Act and criminal law apply, and what is the punishment?',
      date: '2024-09-12'
    },
    {
      title: 'Police Refusing FIR (Zero FIR Right)',
      category: 'Citizen Rights',
      query: 'Can a police station refuse to register my FIR because the offense occurred in another jurisdiction, or does Section 173 of the Bharatiya Nagarik Suraksha Sanhita mandate registration of a Zero FIR?',
      date: '2024-08-20'
    },
    {
      title: '2021 Theft (IPC 379)',
      category: 'IPC Historical',
      query: 'If an incident of theft occurred on 15 March 2021, which section of the Indian Penal Code governed the offense and what was the maximum punishment?',
      date: '2021-03-15'
    },
    {
      title: '2024 Theft & Trespass (BNS 303)',
      category: 'BNS Modern',
      query: 'For a criminal trespass and theft committed on 10 August 2024, what are the applicable provisions under the new Bharatiya Nyaya Sanhita?',
      date: '2024-08-10'
    },
    {
      title: 'Fictional Section (Abstention Test)',
      category: 'Abstention',
      query: 'Under Section 999 of the Indian Cyber Code, what is the mandatory penalty for unauthorized artificial intelligence cloning?',
      date: '2025-05-01'
    }
  ];

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const res = await submitLegalQuery(query, queryDate || undefined, systemMode);
      setResponse(res);
      setActiveResultTab('answer');
    } catch (err: any) {
      setError(err.message || 'Error communicating with legal intelligence backend.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      handleSearch();
    }
  };

  const toggleEvidence = (docId: string) => {
    setExpandedEvidence(prev => ({ ...prev, [docId]: !prev[docId] }));
  };

  const handleCopyAnswer = () => {
    if (!response) return;
    navigator.clipboard.writeText(response.answer);
    setCopiedAnswer(true);
    setTimeout(() => setCopiedAnswer(false), 2000);
  };

  const handleExportMarkdown = () => {
    if (!response) return;
    const mdContent = `# Legal Evidence AI Research Report\n\n**Query:** ${response.query}\n**Incident Date:** ${response.query_date || 'Current / Unspecified'}\n**Pipeline Architecture:** ${response.system_mode}\n**AI Provider / Model:** ${response.active_provider || 'local'} (${response.active_model || 'nyaya-3b'})\n**Support Decision:** ${response.support_decision}\n**Entailment Confidence:** ${(response.confidence_score * 100).toFixed(1)}%\n**Execution Latency:** ${response.latency_ms} ms\n\n---\n\n## Synthesized Legal Response\n\n${response.answer}\n\n---\n\n## Applicable Statutory Provisions\n${response.relevant_provisions.map(p => `- **${p.act} (Sec ${p.section}):** ${p.title} [Status: ${p.temporal_validity || 'VALID'}] - ${p.source_url || 'India Code'}`).join('\n')}\n\n---\n\n## Claim Verification (NLI Entailment)\n${response.verified_claims.map(c => `- [${c.status}] "${c.claim}" (Score: ${c.score.toFixed(2)})`).join('\n')}\n\n---\n\n*Statutory Grounding Disclaimer: ${response.disclaimer}*`;
    
    const blob = new Blob([mdContent], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `legal_evidence_report_${Date.now()}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleReset = () => {
    setQuery('');
    setQueryDate('');
    setResponse(null);
    setError(null);
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 relative">
      <DisclaimerBanner />

      {/* Hero Header */}
      <div className="text-center max-w-2xl mx-auto mb-8">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs font-mono mb-3">
          <Sparkles className="w-3.5 h-3.5 text-amber-400" />
          <span>Statutory Grounding • Temporal Auditing • Nyaya-3B Local LLM</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight font-sans">
          Indian <span className="gradient-text-gold">Legal Information</span> Retrieval Studio
        </h1>
        <p className="mt-2 text-xs sm:text-sm text-slate-400 font-sans leading-relaxed">
          Ask complex statutory questions across the <strong>IPC (1860)</strong>, <strong>BNS (2023)</strong>, <strong>CrPC</strong>, <strong>BNSS</strong>, and <strong>IT Act</strong> with claim-level verification and zero ungrounded hallucinations.
        </p>
      </div>

      {/* Main Search Studio Box */}
      <div className="glass-card rounded-2xl p-5 sm:p-6 shadow-card-elevated border border-white/10 mb-8 relative transition-all">
        <form onSubmit={handleSearch} className="space-y-4">
          {/* Query Text Area */}
          <div className="relative">
            <textarea
              rows={3}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Enter legal query or incident fact pattern (e.g. What provision applied to theft on 15 March 2021 and what was the maximum punishment under the Indian Penal Code?)"
              className="w-full px-4 py-3.5 glass-input rounded-xl text-slate-100 text-sm placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-amber-500/40 transition-all font-sans leading-relaxed"
            />
          </div>

          {/* Quick Scenario Pills */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-[10px] uppercase tracking-wider text-slate-500 font-mono font-bold mr-1">
              Curated Scenarios:
            </span>
            {curatedScenarios.map((sc, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => {
                  setQuery(sc.query);
                  setQueryDate(sc.date);
                }}
                className="text-[11px] px-2.5 py-1 rounded-lg bg-slate-900/90 hover:bg-slate-800 border border-white/5 hover:border-amber-500/30 text-slate-300 hover:text-amber-300 transition-colors font-medium flex items-center gap-1.5"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
                <span>{sc.title}</span>
              </button>
            ))}
          </div>

          {/* Toolbar: Settings Toggle & Submit Button */}
          <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-white/5">
            {/* Advanced Filters Button */}
            <button
              type="button"
              onClick={() => setShowAdvanced(!showAdvanced)}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all border ${
                showAdvanced || queryDate || systemMode !== 'proposed'
                  ? 'bg-amber-500/10 text-amber-300 border-amber-500/30'
                  : 'bg-slate-900/80 text-slate-400 hover:text-slate-200 border-white/5 hover:border-white/10'
              }`}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              <span>Grounding & Pipeline Settings</span>
              {queryDate && (
                <span className="text-[10px] bg-amber-500/20 text-amber-300 px-1.5 py-0.2 rounded font-mono">
                  {queryDate}
                </span>
              )}
              {showAdvanced ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>

            {/* Submit & Reset Buttons */}
            <div className="flex items-center gap-2">
              {response && (
                <button
                  type="button"
                  onClick={handleReset}
                  className="px-3 py-2 rounded-xl text-xs text-slate-400 hover:text-slate-200 hover:bg-slate-900 border border-transparent transition-colors flex items-center gap-1.5"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  <span>Reset</span>
                </button>
              )}

              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="bg-gradient-to-r from-amber-500 to-yellow-500 hover:from-amber-400 hover:to-yellow-400 text-slate-950 font-bold py-2 px-5 rounded-xl transition-all duration-200 flex items-center gap-2 text-xs shadow-glow-gold disabled:opacity-40 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <div className="w-3.5 h-3.5 border-2 border-slate-950 border-t-transparent rounded-full animate-spin" />
                    <span>Searching Statutes...</span>
                  </>
                ) : (
                  <>
                    <Search className="w-3.5 h-3.5 text-slate-950" />
                    <span>Execute Legal Search</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Expandable Advanced Grounding Panel */}
          {showAdvanced && (
            <div className="p-4 rounded-xl bg-slate-950/80 border border-white/10 mt-3 grid grid-cols-1 md:grid-cols-3 gap-4 text-xs animate-in fade-in duration-200">
              {/* Reference Date */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1.5 flex items-center gap-1.5">
                  <Calendar className="w-3.5 h-3.5 text-amber-400" />
                  <span>Incident Reference Date</span>
                </label>
                <input
                  type="date"
                  value={queryDate}
                  onChange={(e) => setQueryDate(e.target.value)}
                  className="w-full px-3 py-1.5 glass-input rounded-lg text-slate-200 font-mono text-xs focus:outline-none"
                />
                <div className="flex gap-2 mt-1.5 text-[10px] text-slate-400 font-mono">
                  <button type="button" onClick={() => setQueryDate('2021-03-15')} className="hover:text-amber-300 underline">
                    2021 (IPC)
                  </button>
                  <span>•</span>
                  <button type="button" onClick={() => setQueryDate('2024-08-10')} className="hover:text-amber-300 underline">
                    2024 (BNS)
                  </button>
                  <span>•</span>
                  <button type="button" onClick={() => setQueryDate('')} className="hover:text-amber-300 underline">
                    Clear Date
                  </button>
                </div>
              </div>

              {/* Pipeline Mode */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1.5 flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-amber-400" />
                  <span>Pipeline Architecture</span>
                </label>
                <select
                  value={systemMode}
                  onChange={(e) => setSystemMode(e.target.value)}
                  className="w-full px-3 py-1.5 glass-input rounded-lg text-slate-200 text-xs focus:outline-none font-medium"
                >
                  <option value="proposed" className="bg-slate-900 text-amber-300 font-bold">★ Proposed: Full Reliability Pipeline</option>
                  <option value="hybrid_reranked" className="bg-slate-900">Baseline 4: Hybrid RAG + Reranking</option>
                  <option value="hybrid_rag" className="bg-slate-900">Baseline 3: Hybrid RAG (BM25 + Dense)</option>
                  <option value="standard_rag" className="bg-slate-900">Baseline 2: Standard RAG (Dense Only)</option>
                  <option value="llm_only" className="bg-slate-900">Baseline 1: LLM-Only (Zero-Shot Direct)</option>
                </select>
                <p className="text-[10px] text-slate-500 mt-1">
                  {systemMode === 'proposed'
                    ? 'Includes BM25, Dense, Rerank, Temporal check & NLI verification.'
                    : 'Ablation baseline mode for experimental evaluation.'}
                </p>
              </div>

              {/* Local LLM Engine */}
              <div>
                <label className="block text-slate-300 font-semibold mb-1.5 flex items-center gap-1.5">
                  <Cpu className="w-3.5 h-3.5 text-amber-400" />
                  <span>Local LLM Engine</span>
                </label>
                <div className="flex items-center justify-between p-2 rounded-lg bg-slate-900 border border-white/5">
                  <div>
                    <span className="text-[11px] font-bold text-slate-200 block">Nyaya-3B / Ollama</span>
                    <span className="text-[10px] text-slate-400 font-mono">http://localhost:11434</span>
                  </div>
                  {onOpenOllamaModal && (
                    <button
                      type="button"
                      onClick={onOpenOllamaModal}
                      className="px-2 py-1 rounded bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 text-[10px] font-semibold border border-amber-500/30 transition-colors"
                    >
                      Configure
                    </button>
                  )}
                </div>
              </div>
            </div>
          )}
        </form>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="glass-card bg-rose-950/25 border-rose-500/40 text-rose-300 p-4 rounded-xl mb-6 text-xs flex items-center gap-3">
          <XOctagon className="w-4 h-4 text-rose-400 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Tabbed Results Canvas */}
      {response && (
        <div className="glass-card rounded-2xl p-5 sm:p-7 shadow-card-elevated border border-white/10 relative transition-all">
          {/* Result Overview Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-white/10">
            {/* Left: Support Status Pill */}
            <div className="flex items-center gap-2.5">
              {response.support_decision === 'SUPPORTED' ? (
                <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-emerald-500/15 text-emerald-300 border border-emerald-500/35 shadow-glow-emerald">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                  <span>SUPPORTED BY STATUTE</span>
                </div>
              ) : response.support_decision === 'PARTIALLY_SUPPORTED' ? (
                <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-amber-500/15 text-amber-300 border border-amber-500/35">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                  <span>PARTIALLY SUPPORTED (ADVISORY)</span>
                </div>
              ) : response.support_decision === 'OUT_OF_SCOPE' ? (
                <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-blue-500/15 text-blue-300 border border-blue-500/35">
                  <AlertTriangle className="w-3.5 h-3.5 text-blue-400" />
                  <span>OUT OF SCOPE / ADVISORY</span>
                </div>
              ) : (
                <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold bg-amber-500/15 text-amber-300 border border-amber-500/35">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                  <span>ADVISORY GUIDANCE: PARTIAL STATUTORY SUPPORT</span>
                </div>
              )}

              {/* Reference Era Badge */}
              {response.query_date && (
                <span className={`text-[10px] px-2 py-0.5 rounded-md font-mono font-bold ${
                  new Date(response.query_date) < new Date('2024-07-01')
                    ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
                    : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                }`}>
                  {new Date(response.query_date) < new Date('2024-07-01') ? '⏮ IPC 1860 Era' : '⏭ BNS 2023 Era'}
                </span>
              )}
            </div>

            {/* Right: Metadata & Actions */}
            <div className="flex items-center gap-2">
              <div className="text-[11px] font-mono text-slate-400 bg-slate-900 px-2.5 py-1 rounded-lg border border-white/5 flex items-center gap-1.5">
                <Clock className="w-3 h-3 text-slate-500" />
                <span>{response.latency_ms} ms</span>
              </div>

              {response.active_model && (
                <div className="text-[11px] font-mono text-amber-300 bg-amber-500/10 px-2.5 py-1 rounded-lg border border-amber-500/25 flex items-center gap-1">
                  <Cpu className="w-3 h-3 text-amber-400" />
                  <span>{response.active_model}</span>
                </div>
              )}

              <button
                onClick={handleCopyAnswer}
                className="flex items-center gap-1 text-xs text-slate-300 hover:text-white bg-slate-850 hover:bg-slate-800 px-2.5 py-1 rounded-lg border border-white/10 transition-colors"
                title="Copy Answer"
              >
                {copiedAnswer ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                <span>{copiedAnswer ? 'Copied' : 'Copy'}</span>
              </button>

              <button
                onClick={handleExportMarkdown}
                className="flex items-center gap-1 text-xs text-slate-300 hover:text-white bg-slate-850 hover:bg-slate-800 px-2.5 py-1 rounded-lg border border-white/10 transition-colors"
                title="Export Research Report (.md)"
              >
                <Download className="w-3 h-3 text-amber-400" />
                <span>Export</span>
              </button>
            </div>
          </div>

          {/* Navigation Tabs for Results */}
          <div className="flex border-b border-white/10 mt-4 space-x-2 text-xs font-semibold overflow-x-auto">
            <button
              onClick={() => setActiveResultTab('answer')}
              className={`pb-2.5 px-3 border-b-2 transition-all flex items-center gap-1.5 whitespace-nowrap ${
                activeResultTab === 'answer'
                  ? 'border-amber-400 text-amber-300'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span>Synthesized Answer</span>
            </button>

            <button
              onClick={() => setActiveResultTab('provisions')}
              className={`pb-2.5 px-3 border-b-2 transition-all flex items-center gap-1.5 whitespace-nowrap ${
                activeResultTab === 'provisions'
                  ? 'border-amber-400 text-amber-300'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>Applicable Provisions ({response.relevant_provisions.length})</span>
            </button>

            <button
              onClick={() => setActiveResultTab('verification')}
              className={`pb-2.5 px-3 border-b-2 transition-all flex items-center gap-1.5 whitespace-nowrap ${
                activeResultTab === 'verification'
                  ? 'border-amber-400 text-amber-300'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Claim Entailment ({response.verified_claims.length})</span>
            </button>

            <button
              onClick={() => setActiveResultTab('evidence')}
              className={`pb-2.5 px-3 border-b-2 transition-all flex items-center gap-1.5 whitespace-nowrap ${
                activeResultTab === 'evidence'
                  ? 'border-amber-400 text-amber-300'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              <span>Retrieved Evidence ({response.evidence.length})</span>
            </button>
          </div>

          {/* Tab 1: Synthesized Answer */}
          {activeResultTab === 'answer' && (
            <div className="pt-5 animate-in fade-in duration-200">
              {/* Plain-Language Verification & Advisory Notice if present */}
              {response.abstention_reason && (
                <div className="mb-4 p-4 bg-amber-950/20 border border-amber-500/30 rounded-xl text-xs text-amber-200">
                  <div className="flex items-center gap-2 mb-1.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
                    <strong className="text-amber-300 uppercase tracking-wide text-[10px] font-bold">
                      Verification Grounding Notice:
                    </strong>
                  </div>
                  <p className="leading-relaxed text-slate-300 font-sans">
                    {response.abstention_reason}
                  </p>
                  <p className="text-[11px] text-amber-300/80 mt-2 font-mono">
                    💡 An informational AI response has been synthesized below to help guide your inquiry.
                  </p>
                </div>
              )}

              {/* Main Answer Text rendered in ChatGPT 4-card format */}
              <div className="p-4 sm:p-5 rounded-2xl bg-slate-950/60 border border-white/10 shadow-inner">
                <FormattedLegalAnswer content={response.answer} />
              </div>

              {/* Quick Summary Pill Bar of Cited Sections */}
              {response.relevant_provisions.length > 0 && (
                <div className="mt-4 flex flex-wrap items-center gap-2">
                  <span className="text-[10px] uppercase font-mono text-slate-500 font-bold">
                    Cited Provisions:
                  </span>
                  {response.relevant_provisions.map((p, idx) => (
                    <span
                      key={idx}
                      className="text-xs px-2.5 py-1 rounded-lg bg-slate-900 border border-white/10 text-amber-300 font-mono flex items-center gap-1.5"
                    >
                      <strong>{p.act} Sec {p.section}</strong>
                      {p.temporal_validity && (
                        <span className="text-[9px] text-emerald-400 font-bold">
                          [{p.temporal_validity}]
                        </span>
                      )}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Tab 2: Applicable Provisions */}
          {activeResultTab === 'provisions' && (
            <div className="pt-5 space-y-3 animate-in fade-in duration-200">
              {response.relevant_provisions.length === 0 ? (
                <p className="text-xs text-slate-500 italic py-4">No specific provisions cited.</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
                  {response.relevant_provisions.map((p, idx) => (
                    <div key={idx} className="p-4 rounded-xl bg-slate-900/80 border border-white/5 hover:border-amber-500/30 transition-all flex flex-col justify-between">
                      <div>
                        <div className="flex items-center justify-between gap-2 mb-1.5">
                          <span className="font-bold text-sm text-white font-sans">
                            {p.act} (Section {p.section})
                          </span>
                          {p.temporal_validity && (
                            <span className={`text-[10px] px-2 py-0.5 rounded-full font-mono font-bold ${
                              p.temporal_validity === 'VALID'
                                ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                                : 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                            }`}>
                              {p.temporal_validity}
                            </span>
                          )}
                        </div>
                        {p.title && (
                          <p className="text-xs text-amber-300/90 font-medium mb-1">{p.title}</p>
                        )}
                        {p.temporal_note && (
                          <p className="text-xs text-slate-400 italic mb-2 leading-relaxed">{p.temporal_note}</p>
                        )}
                      </div>

                      {p.source_url && (
                        <a
                          href={p.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-xs text-amber-400 hover:text-amber-300 font-medium flex items-center gap-1 mt-2.5 pt-2 border-t border-white/5"
                        >
                          <span>Official India Code Gazette</span>
                          <ArrowUpRight className="w-3.5 h-3.5" />
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Tab 3: Claim Verification Table */}
          {activeResultTab === 'verification' && (
            <div className="pt-5 animate-in fade-in duration-200">
              <ClaimVerificationTable claims={response.verified_claims} />
            </div>
          )}

          {/* Tab 4: Retrieved Evidence */}
          {activeResultTab === 'evidence' && (
            <div className="pt-5 space-y-3 animate-in fade-in duration-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-400">
                  Retrieved & Reranked via Cross-Encoder Semantic Scoring:
                </span>
                <span className="text-[10px] font-mono text-slate-500">
                  Top {response.evidence.length} Passages
                </span>
              </div>

              {response.evidence.map((ev, idx) => {
                const doc = ev.document;
                const isExpanded = !!expandedEvidence[doc.document_id];
                return (
                  <div key={doc.document_id} className="rounded-xl border border-white/5 overflow-hidden bg-slate-900/60">
                    <div
                      className="p-3.5 bg-slate-900/80 flex items-center justify-between cursor-pointer hover:bg-slate-850 transition-colors"
                      onClick={() => toggleEvidence(doc.document_id)}
                    >
                      <div className="flex items-center gap-3">
                        <span className="font-mono text-xs font-bold bg-amber-500/15 text-amber-300 border border-amber-500/25 px-2 py-0.5 rounded">
                          #{idx + 1}
                        </span>
                        <div>
                          <span className="font-semibold text-xs sm:text-sm text-white">
                            {doc.act_name} - Section {doc.section}: {doc.title}
                          </span>
                          <div className="flex flex-wrap items-center gap-2.5 text-[11px] font-mono text-slate-400 mt-0.5">
                            <span>BM25: <strong className="text-slate-200">{ev.bm25_score ?? 0}</strong></span>
                            <span>Dense: <strong className="text-slate-200">{ev.vector_score ?? 0}</strong></span>
                            <span>Rerank: <strong className="text-emerald-400">{ev.rerank_score ?? 0}</strong></span>
                          </div>
                        </div>
                      </div>

                      <div className="p-1 text-slate-400 hover:text-white rounded bg-slate-800">
                        {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                      </div>
                    </div>

                    <div className={`p-4 border-t border-white/5 bg-slate-950/80 ${isExpanded ? 'block' : 'hidden'}`}>
                      <p className="text-xs sm:text-sm text-slate-200 font-serif leading-relaxed mb-3">
                        "{doc.text}"
                      </p>
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] text-slate-300 bg-slate-900/90 p-2.5 rounded-lg border border-white/5 font-mono">
                        <div><span className="text-slate-500">Enacted:</span> {doc.effective_from || 'N/A'}</div>
                        <div><span className="text-slate-500">Repealed:</span> {doc.effective_to || 'In Force'}</div>
                        <div><span className="text-slate-500">Version:</span> {doc.version}</div>
                        <div><span className="text-slate-500">Doc ID:</span> {doc.document_id}</div>
                      </div>
                    </div>
                  </div>
                );
              })}
              {response.case_precedents && response.case_precedents.length > 0 && (
                <div className="pt-4 mt-4 border-t border-white/10 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-blue-300">
                      Supplementary Supreme Court Case-Law Precedents ({response.case_precedents.length})
                    </span>
                    <span className="text-[10px] font-mono text-slate-500">
                      SC Case QA Corpus
                    </span>
                  </div>
                  {response.case_precedents.map((cp, idx) => (
                    <div key={cp.document.document_id} className="rounded-xl border border-blue-500/20 bg-blue-950/20 p-4 space-y-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-semibold text-xs sm:text-sm text-blue-200">
                          #{idx + 1} {cp.document.chapter || 'Supreme Court Judgment'}
                        </span>
                        <div className="flex items-center gap-2 text-[10px] font-mono">
                          <span className="px-2 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30">
                            {cp.document.section}
                          </span>
                          {cp.rerank_score !== undefined && (
                            <span className="text-emerald-300">Rerank: {cp.rerank_score}</span>
                          )}
                        </div>
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed font-serif">
                        "{cp.document.text}"
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
