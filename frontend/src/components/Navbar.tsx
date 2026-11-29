import React, { useEffect, useState } from 'react';
import { Scale, BookOpen, BarChart3, Database, Cpu, Sparkles, Server, MessageSquare } from 'lucide-react';
import { getLLMStatus } from '../services/api';
import { LLMStatus } from '../types';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  onOpenOllamaModal: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ activeTab, setActiveTab, onOpenOllamaModal }) => {
  const [llmStatus, setLlmStatus] = useState<LLMStatus | null>(null);

  useEffect(() => {
    getLLMStatus()
      .then(setLlmStatus)
      .catch(() => setLlmStatus(null));
  }, []);

  const tabs = [
    { id: 'query', label: 'Query Studio', icon: Scale, badge: 'Live RAG' },
    { id: 'chat', label: 'Legal AI Chat', icon: MessageSquare, badge: 'ChatGPT' },
    { id: 'evidence', label: 'Evidence Explorer', icon: BookOpen },
    { id: 'eval', label: 'Evaluation Benchmarks', icon: BarChart3, badge: '5 Baselines' },
    { id: 'kb', label: 'Statutory Corpus', icon: Database },
    { id: 'methodology', label: 'Methodology & Ethics', icon: Cpu },
  ];

  return (
    <header className="bg-slate-950/85 backdrop-blur-xl border-b border-white/10 sticky top-0 z-40 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 gap-4">
          {/* Brand Logo */}
          <div
            className="flex items-center space-x-3 cursor-pointer group shrink-0"
            onClick={() => setActiveTab('query')}
          >
            <div className="relative">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-amber-600 via-amber-500 to-yellow-400 p-0.5 shadow-glow-gold transition-transform group-hover:scale-105 duration-200">
                <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                  <Scale className="w-4 h-4 text-amber-400" />
                </div>
              </div>
              <span className="absolute -bottom-0.5 -right-0.5 flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
            </div>
            
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-extrabold text-base tracking-tight text-white font-sans">
                  Legal Evidence <span className="gradient-text-gold">AI</span>
                </span>
                <span className="text-[9px] bg-amber-500/15 text-amber-300 border border-amber-500/30 px-1.5 py-0.2 rounded-md font-mono font-semibold">
                  CSE
                </span>
              </div>
              <p className="text-[10px] text-slate-400 hidden md:block">
                Trustworthy Indian Legal Retrieval & Temporal Grounding
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="hidden lg:flex items-center space-x-1 overflow-x-auto py-1">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
                    isActive
                      ? 'bg-amber-500/15 text-amber-300 border border-amber-500/30 shadow-glow-gold'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900 border border-transparent'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-amber-400' : 'text-slate-500'}`} />
                  <span>{tab.label}</span>
                  {tab.badge && (
                    <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono ${
                      isActive ? 'bg-amber-500/30 text-amber-200' : 'bg-slate-800 text-slate-400'
                    }`}>
                      {tab.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Action: Local Ollama / Model Selector Pill */}
          <div className="flex items-center gap-2">
            <button
              onClick={onOpenOllamaModal}
              className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-900/90 hover:bg-slate-850 border border-white/10 hover:border-amber-500/30 transition-all text-xs group"
              title="Configure Local LLM Engine (Nyaya-3B / Ollama / Groq)"
            >
              <div className="relative flex items-center justify-center">
                <span className={`w-2 h-2 rounded-full ${
                  llmStatus?.ollama_online ? 'bg-emerald-400' : 'bg-amber-400'
                }`} />
                {llmStatus?.ollama_online && (
                  <span className="animate-ping absolute inline-flex h-2 w-2 rounded-full bg-emerald-400 opacity-75" />
                )}
              </div>
              <div className="text-left hidden sm:block">
                <div className="text-[10px] text-slate-400 font-mono flex items-center gap-1">
                  <Server className="w-2.5 h-2.5 text-amber-400" />
                  <span>AI Engine:</span>
                </div>
                <div className="text-xs font-bold text-slate-200 group-hover:text-amber-300 transition-colors truncate max-w-[140px]">
                  {llmStatus?.has_nyaya
                    ? 'Nyaya-3B (Ollama)'
                    : llmStatus?.ollama_online
                    ? 'Ollama (Online)'
                    : 'Groq / Deterministic'}
                </div>
              </div>
              <span className="text-[10px] bg-slate-800 text-slate-300 px-1.5 py-0.5 rounded border border-white/10 group-hover:border-amber-500/30 font-mono">
                Setup
              </span>
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Nav strip */}
      <div className="lg:hidden flex space-x-1 overflow-x-auto px-4 py-1.5 border-t border-white/5 bg-slate-950/90">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-1 px-2.5 py-1 rounded-md text-[11px] font-semibold whitespace-nowrap transition-all ${
                isActive
                  ? 'bg-amber-500/15 text-amber-300 border border-amber-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Icon className="w-3 h-3" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>
    </header>
  );
};
