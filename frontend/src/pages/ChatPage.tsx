import React, { useState, useRef, useEffect } from 'react';
import {
  Send,
  Bot,
  User,
  Sparkles,
  Scale,
  Copy,
  Check,
  RotateCcw,
  BookOpen,
  ShieldCheck,
  AlertCircle,
  ExternalLink,
  ChevronDown,
  ChevronUp,
  Zap,
  Info
} from 'lucide-react';
import { sendChatMessage } from '../services/api';
import { ChatMessage, RelevantProvision } from '../types';
import { FormattedLegalAnswer } from '../components/FormattedLegalAnswer';

const STARTER_PROMPTS = [
  {
    icon: '💳',
    title: 'UPI / Online Cyber Fraud',
    prompt: 'I was tricked into an online transfer and lost money. What immediate steps and legal remedies are available under the IT Act and Bharatiya Nyaya Sanhita?'
  },
  {
    icon: '🚨',
    title: 'Police Refusal to File FIR',
    prompt: 'What are my legal rights if a police officer refuses to register an FIR for a cognizable offense under the new criminal law BNSS 2023?'
  },
  {
    icon: '🔄',
    title: 'BNS vs Old IPC for Cheating',
    prompt: 'What is the exact difference between the old Section 420 IPC and the new Section 318(4) of Bharatiya Nyaya Sanhita (BNS)?'
  },
  {
    icon: '🏢',
    title: 'Unlawful Deposit Withholding',
    prompt: 'My landlord is refusing to refund my security deposit after moving out. How do I legally proceed to recover my money?'
  }
];

export const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [expandedCitations, setExpandedCitations] = useState<Record<string, boolean>>({});
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (textToSend?: string) => {
    const queryText = (textToSend || input).trim();
    if (!queryText || loading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: queryText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    const newHistory = [...messages, userMsg];
    setMessages(newHistory);
    setInput('');
    setLoading(true);

    try {
      const apiPayload = newHistory.map(m => ({ role: m.role, content: m.content }));
      const response = await sendChatMessage(apiPayload, 4);

      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.reply,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        citations: response.citations,
        evidence: response.evidence,
        case_precedents: response.case_precedents || [],
        provider: response.provider,
        model: response.model,
        latency_ms: response.latency_ms
      };

      setMessages(prev => [...prev, assistantMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: `err-${Date.now()}`,
        role: 'assistant',
        content: `### ⚠️ Service Notice\nUnable to complete response via Groq API. Reason: ${err.message || 'Unknown network error'}.\n\nPlease verify network connectivity or check if local synthesis is running.`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        provider: 'fallback',
        model: 'error'
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const toggleCitations = (id: string) => {
    setExpandedCitations(prev => ({ ...prev, [id]: !prev[id] }));
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 flex flex-col h-[calc(100vh-4rem)]">
      {/* Top Header / Mode Bar */}
      <div className="flex items-center justify-between pb-4 border-b border-white/10 shrink-0">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-500 via-amber-400 to-yellow-300 p-0.5 shadow-glow-gold flex items-center justify-center">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-amber-400" />
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-extrabold text-base tracking-tight text-white">
                Legal AI <span className="gradient-text-gold">Chat</span>
              </h1>
              <span className="text-[10px] bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 px-2 py-0.5 rounded-full font-mono flex items-center gap-1">
                <Zap className="w-2.5 h-2.5" />
                Groq LLaMA / Qwen
              </span>
              <span className="text-[10px] bg-blue-500/20 text-blue-300 border border-blue-500/30 px-2 py-0.5 rounded-full font-mono">
                India Code Grounded
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Conversational legal advisor for everyday citizens — plain language, relevant sections, and action steps.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {messages.length > 0 && (
            <button
              onClick={() => setMessages([])}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-white/10 text-xs text-slate-300 hover:text-white transition-colors"
              title="Clear current conversation"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>New Chat</span>
            </button>
          )}
        </div>
      </div>

      {/* Main Conversation Stream */}
      <div className="flex-1 overflow-y-auto py-6 space-y-6 pr-1">
        {messages.length === 0 ? (
          /* Empty State / Welcome Screen */
          <div className="h-full flex flex-col justify-center items-center text-center max-w-2xl mx-auto py-8">
            <div className="w-16 h-16 rounded-2xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center mb-4 shadow-glow-gold">
              <Scale className="w-8 h-8 text-amber-400" />
            </div>

            <h2 className="text-2xl font-bold text-white mb-2 tracking-tight">
              How can I assist you with Indian Law today?
            </h2>
            <p className="text-sm text-slate-400 mb-8 max-w-lg leading-relaxed">
              Ask any question in plain everyday words. I will search the official statutory database (BNS 2023, IPC, CrPC, BNSS, IT Act) and explain your legal options clearly.
            </p>

            {/* Prompt Cards Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full text-left">
              {STARTER_PROMPTS.map((starter, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSend(starter.prompt)}
                  className="p-4 rounded-xl bg-slate-900/80 hover:bg-slate-850 border border-white/10 hover:border-amber-500/40 transition-all group flex flex-col justify-between"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-lg">{starter.icon}</span>
                    <span className="font-semibold text-xs text-slate-200 group-hover:text-amber-300 transition-colors">
                      {starter.title}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 line-clamp-2">
                    "{starter.prompt}"
                  </p>
                </button>
              ))}
            </div>
          </div>
        ) : (
          /* Messages List */
          messages.map((msg, index) => {
            const isUser = msg.role === 'user';
            const msgId = msg.id || `msg-${index}`;
            const isCitationsOpen = expandedCitations[msgId] ?? false;

            return (
              <div
                key={msgId}
                className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}
              >
                {!isUser && (
                  <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-500 to-yellow-400 p-0.5 shrink-0 mt-1 shadow-glow-gold">
                    <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                      <Bot className="w-4 h-4 text-amber-400" />
                    </div>
                  </div>
                )}

                <div className={`max-w-3xl flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
                  {/* Message Bubble */}
                  <div
                    className={`rounded-2xl p-4 transition-all ${
                      isUser
                        ? 'bg-amber-600 text-white rounded-tr-sm shadow-md'
                        : 'bg-slate-900/90 border border-white/10 rounded-tl-sm shadow-lg w-full'
                    }`}
                  >
                    {isUser ? (
                      <p className="text-sm font-medium whitespace-pre-wrap leading-relaxed">
                        {msg.content}
                      </p>
                    ) : (
                      <FormattedLegalAnswer content={msg.content} />
                    )}
                  </div>

                  {/* Assistant Footer: Citations, Metadata & Copy */}
                  {!isUser && (
                    <div className="mt-2 w-full flex flex-col gap-2">
                      {/* Citations & SC Case Precedents Accordion */}
                      {((msg.citations && msg.citations.length > 0) || (msg.case_precedents && msg.case_precedents.length > 0)) && (
                        <div className="w-full bg-slate-950/60 border border-white/5 rounded-xl p-2.5 text-xs">
                          <button
                            onClick={() => toggleCitations(msgId)}
                            className="w-full flex items-center justify-between text-slate-400 hover:text-slate-200 font-mono text-[11px]"
                          >
                            <span className="flex items-center gap-1.5">
                              <BookOpen className="w-3.5 h-3.5 text-blue-400" />
                              <span>
                                Referenced Legal Provisions ({msg.citations?.length || 0})
                                {msg.case_precedents && msg.case_precedents.length > 0
                                  ? ` • SC Case Precedents (${msg.case_precedents.length})`
                                  : ''}
                              </span>
                            </span>
                            {isCitationsOpen ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                          </button>

                          {isCitationsOpen && (
                            <div className="mt-2.5 pt-2 border-t border-white/5 space-y-1.5">
                              {msg.citations?.map((cite, cIdx) => (
                                <div
                                  key={`cite-${cIdx}`}
                                  className="flex items-center justify-between p-2 rounded-lg bg-slate-900/90 border border-white/5 text-slate-300"
                                >
                                  <div>
                                    <span className="font-semibold text-amber-300">
                                      {cite.act} ({cite.act_code})
                                    </span>
                                    <span className="mx-1 text-slate-500">•</span>
                                    <span className="font-mono text-slate-200">
                                      Sec {cite.section}
                                    </span>
                                    {cite.title && (
                                      <span className="text-slate-400 ml-1 italic truncate">
                                        - {cite.title}
                                      </span>
                                    )}
                                  </div>
                                  {cite.temporal_validity && (
                                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-mono">
                                      {cite.temporal_validity}
                                    </span>
                                  )}
                                </div>
                              ))}

                              {msg.case_precedents && msg.case_precedents.length > 0 && (
                                <div className="pt-1.5 space-y-1.5">
                                  <div className="text-[10px] uppercase tracking-wider font-mono text-blue-300 font-semibold px-1">
                                    Matched Supreme Court Precedents
                                  </div>
                                  {msg.case_precedents.map((cp, pIdx) => (
                                    <div
                                      key={`cp-${pIdx}`}
                                      className="p-2.5 rounded-lg bg-blue-950/30 border border-blue-500/20 text-slate-300 space-y-1"
                                    >
                                      <div className="flex items-center justify-between gap-2">
                                        <span className="font-semibold text-blue-300">
                                          {cp.document.chapter || 'Supreme Court Judgment'}
                                        </span>
                                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-200 font-mono">
                                          {cp.document.section}
                                        </span>
                                      </div>
                                      <p className="text-[11px] text-slate-300 leading-relaxed">
                                        {cp.document.text}
                                      </p>
                                    </div>
                                  ))}
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      )}

                      {/* Action Bar */}
                      <div className="flex items-center justify-between text-[11px] text-slate-500 px-1">
                        <div className="flex items-center gap-2">
                          {msg.latency_ms && (
                            <span className="font-mono text-slate-400">
                              ⚡ {(msg.latency_ms / 1000).toFixed(2)}s
                            </span>
                          )}
                          {msg.model && (
                            <span className="font-mono text-slate-400">
                              • {msg.model}
                            </span>
                          )}
                        </div>

                        <button
                          onClick={() => copyToClipboard(msg.content, msgId)}
                          className="flex items-center gap-1 text-slate-400 hover:text-amber-300 transition-colors"
                        >
                          {copiedId === msgId ? (
                            <>
                              <Check className="w-3 h-3 text-emerald-400" />
                              <span className="text-emerald-400">Copied</span>
                            </>
                          ) : (
                            <>
                              <Copy className="w-3 h-3" />
                              <span>Copy</span>
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                {isUser && (
                  <div className="w-8 h-8 rounded-xl bg-slate-800 border border-white/10 shrink-0 mt-1 flex items-center justify-center">
                    <User className="w-4 h-4 text-slate-300" />
                  </div>
                )}
              </div>
            );
          })
        )}

        {/* Loading Indicator */}
        {loading && (
          <div className="flex gap-3 justify-start items-center">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-amber-500 to-yellow-400 p-0.5 shrink-0 shadow-glow-gold">
              <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
                <Bot className="w-4 h-4 text-amber-400 animate-pulse" />
              </div>
            </div>
            <div className="bg-slate-900 border border-white/10 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-3">
              <div className="flex gap-1.5">
                <span className="w-2 h-2 rounded-full bg-amber-400 animate-bounce" style={{ animationDelay: '0ms' }}></span>
                <span className="w-2 h-2 rounded-full bg-amber-400 animate-bounce" style={{ animationDelay: '150ms' }}></span>
                <span className="w-2 h-2 rounded-full bg-amber-400 animate-bounce" style={{ animationDelay: '300ms' }}></span>
              </div>
              <span className="text-xs text-slate-400 font-mono">
                Consulting Indian statutes & synthesizing with Groq...
              </span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Box Footer */}
      <div className="pt-3 border-t border-white/10 shrink-0">
        <div className="relative rounded-2xl bg-slate-900/90 border border-white/15 focus-within:border-amber-500/50 shadow-lg transition-all p-2 flex items-center gap-2">
          <textarea
            ref={inputRef}
            rows={1}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask any Indian legal question (e.g. rights if arrested, cyber fraud, landlord dispute)..."
            className="w-full bg-transparent text-slate-100 placeholder-slate-500 text-sm px-3 py-1.5 focus:outline-none resize-none max-h-32"
          />

          <button
            onClick={() => handleSend()}
            disabled={!input.trim() || loading}
            className={`p-2.5 rounded-xl transition-all ${
              input.trim() && !loading
                ? 'bg-gradient-to-r from-amber-500 to-yellow-500 text-slate-950 hover:brightness-110 shadow-glow-gold cursor-pointer'
                : 'bg-slate-800 text-slate-600 cursor-not-allowed'
            }`}
            title="Send Message (Enter)"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>

        <div className="flex items-center justify-center gap-1.5 mt-2 text-[11px] text-slate-500">
          <Info className="w-3 h-3 text-slate-400" />
          <span>
            Responses are grounded in official Indian statutory law. Always consult a verified advocate for formal court representation.
          </span>
        </div>
      </div>
    </div>
  );
};
