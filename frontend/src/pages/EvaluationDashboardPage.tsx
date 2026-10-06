import React, { useState, useEffect } from 'react';
import { getEvaluationSummary, runEvaluation } from '../services/api';
import { SystemEvaluationMetrics } from '../types';
import { BarChart3, RefreshCw, Award, CheckCircle2, AlertTriangle, ShieldCheck, Clock, Layers, Sparkles } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from 'recharts';

export const EvaluationDashboardPage: React.FC = () => {
  const [data, setData] = useState<Record<string, SystemEvaluationMetrics> | null>(null);
  const [evaluating, setEvaluating] = useState(false);
  const [selectedTestCase, setSelectedTestCase] = useState<any | null>(null);

  const fetchSummary = async () => {
    try {
      const res = await getEvaluationSummary();
      if (res.status === 'AVAILABLE') {
        setData(res.summary);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunEvaluation = async () => {
    setEvaluating(true);
    try {
      await runEvaluation();
      await fetchSummary();
    } catch (err) {
      console.error(err);
    } finally {
      setEvaluating(false);
    }
  };

  useEffect(() => {
    fetchSummary();
  }, []);

  const chartData = data
    ? Object.keys(data).map((k) => ({
        name: k.replace('_', ' ').toUpperCase(),
        'Recall@5': Number(((data[k].recall_at_k || 0) * 100).toFixed(1)),
        'Citation Acc (%)': Number((data[k].citation_accuracy || 0).toFixed(1)),
        'Temporal Acc (%)': Number((data[k].temporal_accuracy || 0).toFixed(1)),
        'Abstention F1': Number(((data[k].abstention_f1 || 0) * 100).toFixed(1))
      }))
    : [];

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="glass-card rounded-3xl p-6 sm:p-8 shadow-card-elevated mb-8 border border-white/10 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-500/10 border border-amber-500/25 text-amber-300 text-xs font-mono font-medium mb-2">
            <BarChart3 className="w-3.5 h-3.5 text-amber-400" />
            <span>Empirical Research Benchmark</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight font-sans">
            5-Way Baseline <span className="gradient-text-gold">Comparative Evaluation</span>
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Empirically comparing <strong>LLM-Only</strong>, <strong>Standard RAG</strong>, <strong>Hybrid RAG</strong>, <strong>Hybrid + Reranking</strong>, and the <strong>Proposed Reliability Pipeline</strong>.
          </p>
        </div>

        <button
          onClick={handleRunEvaluation}
          disabled={evaluating}
          className="bg-gradient-to-r from-amber-500 to-yellow-500 hover:from-amber-400 hover:to-yellow-400 text-slate-950 text-xs font-bold px-5 py-3 rounded-xl transition-all shadow-glow-gold flex items-center gap-2 disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${evaluating ? 'animate-spin' : ''}`} />
          <span>{evaluating ? 'Executing Experiments...' : 'Rerun 5-Way Benchmark'}</span>
        </button>
      </div>

      {!data ? (
        <div className="glass-card rounded-3xl p-12 text-center text-slate-400 text-sm border border-white/10">
          No evaluation records found yet. Click "Rerun 5-Way Benchmark" to execute the evaluation pipeline across all test cases.
        </div>
      ) : (
        <div className="space-y-8">
          {/* Executive KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="glass-card p-6 rounded-2xl border border-white/10 shadow-card-elevated">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                Proposed Citation Accuracy
              </span>
              <div className="text-3xl font-extrabold text-emerald-400 mt-2 font-mono">
                {data['proposed']?.citation_accuracy ?? 0}%
              </div>
              <p className="text-xs text-slate-400 mt-1">vs {data['llm_only']?.citation_accuracy ?? 0}% for Zero-Shot LLM</p>
            </div>

            <div className="glass-card p-6 rounded-2xl border border-white/10 shadow-card-elevated">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                Temporal Validity Accuracy
              </span>
              <div className="text-3xl font-extrabold text-amber-400 mt-2 font-mono">
                {data['proposed']?.temporal_accuracy ?? 0}%
              </div>
              <p className="text-xs text-slate-400 mt-1">Correctly discerns IPC vs BNS transition</p>
            </div>

            <div className="glass-card p-6 rounded-2xl border border-white/10 shadow-card-elevated">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                Controlled Abstention F1
              </span>
              <div className="text-3xl font-extrabold text-amber-300 mt-2 font-mono">
                {((data['proposed']?.abstention_f1 ?? 0) * 100).toFixed(1)}%
              </div>
              <p className="text-xs text-slate-400 mt-1">Refuses fictional / foreign law queries</p>
            </div>

            <div className="glass-card p-6 rounded-2xl border border-white/10 shadow-card-elevated">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                End-to-End Latency
              </span>
              <div className="text-3xl font-extrabold text-slate-100 mt-2 font-mono">
                {data['proposed']?.avg_latency_ms ?? 0} ms
              </div>
              <p className="text-xs text-slate-400 mt-1">Full hybrid rerank + NLI verification</p>
            </div>
          </div>

          {/* Comparative Chart */}
          <div className="glass-card p-6 sm:p-8 rounded-3xl border border-white/10 shadow-card-elevated">
            <h3 className="text-sm font-bold text-white mb-6 flex items-center gap-2">
              <Award className="w-4 h-4 text-amber-400" />
              Comparative System Metrics Across Baselines (%)
            </h3>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 11 }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: 'rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '12px' }} />
                  <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                  <Bar dataKey="Recall@5" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="Citation Acc (%)" fill="#34d399" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="Temporal Acc (%)" fill="#818cf8" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="Abstention F1" fill="#fbbf24" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Empirical Table */}
          <div className="glass-card rounded-3xl overflow-hidden border border-white/10 shadow-card-elevated">
            <div className="px-6 py-4 bg-slate-900/80 border-b border-white/10">
              <h3 className="text-sm font-bold text-white">Full Comparative Empirical Metrics</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950/60 text-slate-400 font-semibold uppercase tracking-wider text-[10px] border-b border-white/5">
                  <tr>
                    <th className="px-5 py-3.5">Architecture</th>
                    <th className="px-5 py-3.5">Recall@5</th>
                    <th className="px-5 py-3.5">MRR</th>
                    <th className="px-5 py-3.5">Citation Acc</th>
                    <th className="px-5 py-3.5">Temporal Acc</th>
                    <th className="px-5 py-3.5">Abstention F1</th>
                    <th className="px-5 py-3.5">Latency</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5 font-mono">
                  {Object.keys(data).map((sys) => {
                    const row = data[sys];
                    const isProposed = sys === 'proposed';
                    return (
                      <tr key={sys} className={isProposed ? 'bg-amber-500/10 font-bold text-white' : 'hover:bg-slate-900/40'}>
                        <td className="px-5 py-4 font-sans uppercase font-extrabold flex items-center gap-2">
                          {isProposed && <Sparkles className="w-3.5 h-3.5 text-amber-400" />}
                          <span>{sys.replace('_', ' ')}</span>
                        </td>
                        <td className="px-5 py-4 text-cyan-300">{((row.recall_at_k || 0) * 100).toFixed(1)}%</td>
                        <td className="px-5 py-4">{(row.mrr || 0).toFixed(3)}</td>
                        <td className="px-5 py-4 text-emerald-400">{(row.citation_accuracy || 0).toFixed(1)}%</td>
                        <td className="px-5 py-4 text-indigo-300">{(row.temporal_accuracy || 0).toFixed(1)}%</td>
                        <td className="px-5 py-4 text-amber-400">{((row.abstention_f1 || 0) * 100).toFixed(1)}%</td>
                        <td className="px-5 py-4 text-slate-400 font-sans">{row.avg_latency_ms} ms</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
