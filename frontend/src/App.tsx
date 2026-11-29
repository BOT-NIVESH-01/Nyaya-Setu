import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { QueryPage } from './pages/QueryPage';
import { ChatPage } from './pages/ChatPage';
import { EvidencePage } from './pages/EvidencePage';
import { EvaluationDashboardPage } from './pages/EvaluationDashboardPage';
import { KnowledgeBasePage } from './pages/KnowledgeBasePage';
import { MethodologyPage } from './pages/MethodologyPage';
import { OllamaModal } from './components/OllamaModal';

export function App() {
  const [activeTab, setActiveTab] = useState('query');
  const [isOllamaModalOpen, setIsOllamaModalOpen] = useState(false);

  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 flex flex-col font-sans relative bg-grid-pattern">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onOpenOllamaModal={() => setIsOllamaModalOpen(true)}
      />
      
      <main className="flex-1 legal-radial-glow">
        {activeTab === 'query' && <QueryPage onOpenOllamaModal={() => setIsOllamaModalOpen(true)} />}
        {activeTab === 'chat' && <ChatPage />}
        {activeTab === 'evidence' && <EvidencePage />}
        {activeTab === 'eval' && <EvaluationDashboardPage />}
        {activeTab === 'kb' && <KnowledgeBasePage />}
        {activeTab === 'methodology' && <MethodologyPage />}
      </main>

      <footer className="bg-slate-950/90 border-t border-white/10 py-6 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <span className="text-slate-400">
            Legal Evidence AI &copy; 2026. CSE Final-Year Research Project.
          </span>
          <span className="font-mono text-slate-400 flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            Official India Code Statutory Knowledge Base
          </span>
        </div>
      </footer>

      {/* Local Ollama / Nyaya-3B Model Configuration Modal */}
      <OllamaModal
        isOpen={isOllamaModalOpen}
        onClose={() => setIsOllamaModalOpen(false)}
        onConfigChanged={() => {}}
      />
    </div>
  );
}

export default App;
