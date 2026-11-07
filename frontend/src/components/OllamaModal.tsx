import React, { useState, useEffect } from 'react';
import { 
  Cpu, CheckCircle2, XCircle, RefreshCw, Copy, Check, 
  Terminal, ExternalLink, HelpCircle, AlertCircle, X, Sparkles
} from 'lucide-react';
import { getLLMStatus } from '../services/api';
import { LLMStatus } from '../types';

interface OllamaModalProps {
  isOpen: boolean;
  onClose: () => void;
  selectedProvider?: string;
  onSelectProvider?: (provider: string, model?: string) => void;
  onConfigChanged?: () => void;
}

export const OllamaModal: React.FC<OllamaModalProps> = ({
  isOpen,
  onClose,
  selectedProvider = 'ollama',
  onSelectProvider,
  onConfigChanged,
}) => {
  const [status, setStatus] = useState<LLMStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [copiedCmd, setCopiedCmd] = useState<string | null>(null);

  const fetchStatus = async () => {
    setLoading(true);
    try {
      const data = await getLLMStatus();
      setStatus(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchStatus();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedCmd(id);
    setTimeout(() => setCopiedCmd(null), 2000);
  };

  const pullCmd = "ollama run hf.co/mradermacher/nyaya-3b-v3-GGUF";
  const aliasCmd = "ollama create nyaya-3b-v3 -f Modelfile";

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-2xl bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl overflow-hidden text-slate-100">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 bg-slate-800/60 border-b border-slate-700/60">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white flex items-center gap-2">
                Local LLM Setup: Nyaya-3B-v3
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-300 border border-amber-500/30">
                  Ollama
                </span>
              </h2>
              <p className="text-xs text-slate-400">
                Run NyayaLabs Indian legal domain model 100% locally & privately on your PC
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 space-y-5 max-h-[80vh] overflow-y-auto">
          {/* Status Bar */}
          <div className="flex flex-wrap items-center justify-between gap-3 p-4 rounded-xl bg-slate-950/70 border border-slate-800">
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400 font-medium">Ollama Server:</span>
                {loading ? (
                  <RefreshCw className="w-3.5 h-3.5 text-amber-400 animate-spin" />
                ) : status?.ollama_online ? (
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">
                    <CheckCircle2 className="w-3.5 h-3.5" /> Online (127.0.0.1:11434)
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-rose-400 bg-rose-500/10 px-2 py-0.5 rounded-full border border-rose-500/20">
                    <XCircle className="w-3.5 h-3.5" /> Offline
                  </span>
                )}
              </div>

              <div className="flex items-center gap-2 pl-3 border-l border-slate-800">
                <span className="text-xs text-slate-400 font-medium">Nyaya-3B:</span>
                {status?.has_nyaya ? (
                  <span className="text-xs font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">
                    Installed & Ready
                  </span>
                ) : (
                  <span className="text-xs text-amber-300 bg-amber-500/10 px-2 py-0.5 rounded-full border border-amber-500/20">
                    Not Detected
                  </span>
                )}
              </div>
            </div>

            <button
              onClick={fetchStatus}
              disabled={loading}
              className="text-xs text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 px-3 py-1.5 rounded-lg border border-slate-700 flex items-center gap-1.5 transition-colors"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>Refresh Status</span>
            </button>
          </div>

          {/* Provider Selection */}
          <div>
            <label className="block text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
              Select Inference Engine:
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => {
                  onSelectProvider?.('ollama', 'nyaya-3b-v3');
                  onConfigChanged?.();
                }}
                className={`p-3.5 rounded-xl border text-left transition-all ${
                  selectedProvider === 'ollama'
                    ? 'bg-amber-500/10 border-amber-500 text-white shadow-sm'
                    : 'bg-slate-950/50 border-slate-800 text-slate-300 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-bold flex items-center gap-1.5 text-amber-300">
                    <Sparkles className="w-4 h-4 text-amber-400" />
                    Local Ollama (Nyaya-3B)
                  </span>
                  {selectedProvider === 'ollama' && (
                    <span className="text-[10px] bg-amber-500 text-slate-950 px-1.5 py-0.5 rounded font-bold">Active</span>
                  )}
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Indian legal LLM fine-tuned by NyayaLabs98 on IPC, BNS, CrPC, BNSS, and IT Act. Runs on local CPU/GPU.
                </p>
              </button>

              <button
                type="button"
                onClick={() => {
                  onSelectProvider?.('groq');
                  onConfigChanged?.();
                }}
                className={`p-3.5 rounded-xl border text-left transition-all ${
                  selectedProvider === 'groq'
                    ? 'bg-blue-500/10 border-blue-500 text-white shadow-sm'
                    : 'bg-slate-950/50 border-slate-800 text-slate-300 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-bold text-blue-300 flex items-center gap-1.5">
                    Cloud Groq (Llama-3.3-70B)
                  </span>
                  {selectedProvider === 'groq' && (
                    <span className="text-[10px] bg-blue-500 text-slate-950 px-1.5 py-0.5 rounded font-bold">Active</span>
                  )}
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">
                  High-speed cloud fallback via Groq API. Requires GROQ_API_KEY in .env.
                </p>
              </button>
            </div>
          </div>

          {/* Quick Setup Instructions */}
          <div className="space-y-3 p-4 rounded-xl bg-slate-950 border border-slate-800">
            <h3 className="text-xs font-bold uppercase tracking-wider text-amber-400 flex items-center gap-1.5">
              <Terminal className="w-4 h-4" />
              How to Download & Run Nyaya-3B Locally in Ollama:
            </h3>

            {/* Step 1 */}
            <div className="space-y-1.5">
              <div className="text-xs text-slate-300 font-semibold flex items-center gap-1.5">
                <span className="w-4 h-4 rounded-full bg-slate-800 text-amber-400 text-[10px] font-bold flex items-center justify-center">1</span>
                Start Ollama Server (if not running):
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs font-mono text-slate-200">
                <code>ollama serve</code>
                <button
                  onClick={() => copyToClipboard('ollama serve', 'serve')}
                  className="p-1 hover:text-amber-400 text-slate-400 transition-colors"
                >
                  {copiedCmd === 'serve' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                </button>
              </div>
            </div>

            {/* Step 2 */}
            <div className="space-y-1.5">
              <div className="text-xs text-slate-300 font-semibold flex items-center gap-1.5">
                <span className="w-4 h-4 rounded-full bg-slate-800 text-amber-400 text-[10px] font-bold flex items-center justify-center">2</span>
                Pull & Run Nyaya-3B GGUF directly from Hugging Face:
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs font-mono text-amber-300">
                <code className="break-all">{pullCmd}</code>
                <button
                  onClick={() => copyToClipboard(pullCmd, 'pull')}
                  className="p-1 hover:text-amber-400 text-slate-400 transition-colors ml-2"
                >
                  {copiedCmd === 'pull' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                </button>
              </div>
            </div>

            {/* Step 3 */}
            <div className="space-y-1.5">
              <div className="text-xs text-slate-300 font-semibold flex items-center gap-1.5">
                <span className="w-4 h-4 rounded-full bg-slate-800 text-amber-400 text-[10px] font-bold flex items-center justify-center">3</span>
                (Optional) Create Short Alias 'nyaya-3b-v3':
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs font-mono text-slate-200">
                <code>{aliasCmd}</code>
                <button
                  onClick={() => copyToClipboard(aliasCmd, 'alias')}
                  className="p-1 hover:text-amber-400 text-slate-400 transition-colors"
                >
                  {copiedCmd === 'alias' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                </button>
              </div>
            </div>

            <div className="pt-2 text-[11px] text-slate-400 flex items-center justify-between">
              <span>HuggingFace: NyayaLabs98/nyaya-3b-v3 (3.1B Qwen2.5 RAFT fine-tune)</span>
              <a
                href="https://huggingface.co/NyayaLabs98/nyaya-3b-v3"
                target="_blank"
                rel="noreferrer"
                className="text-amber-400 hover:text-amber-300 font-semibold flex items-center gap-1"
              >
                View on HuggingFace <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-end px-6 py-4 bg-slate-800/40 border-t border-slate-700/60 gap-3">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 rounded-xl transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
