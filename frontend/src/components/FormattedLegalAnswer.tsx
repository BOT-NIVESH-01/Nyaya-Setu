import React from 'react';
import { Scale, ShieldCheck, AlertCircle } from 'lucide-react';

interface FormattedLegalAnswerProps {
  content: string;
}

function renderInlineFormatting(text: string): React.ReactNode {
  // Split on **bold** spans safely without dangerouslySetInnerHTML
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <strong key={i} className="text-white font-semibold">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

export const FormattedLegalAnswer: React.FC<FormattedLegalAnswerProps> = ({ content }) => {
  const sections = content.split(/(?=###\s+)/g);

  return (
    <div className="space-y-4 text-slate-200 leading-relaxed text-sm">
      {sections.map((section, idx) => {
        const trimmed = section.trim();
        if (!trimmed) return null;

        if (trimmed.startsWith('### 💡 In Plain English') || trimmed.startsWith('### 💡 Direct Answer')) {
          const body = trimmed.replace(/###\s+💡[^\n]*\n?/, '').trim();
          return (
            <div key={idx} className="bg-amber-500/10 border border-amber-500/25 rounded-xl p-4 shadow-sm">
              <div className="flex items-center gap-2 text-amber-300 font-bold text-sm mb-2">
                <span className="text-base">💡</span>
                <span>In Plain English</span>
              </div>
              <div className="text-slate-200 whitespace-pre-wrap">{renderInlineFormatting(body)}</div>
            </div>
          );
        }

        if (trimmed.startsWith('### ⚖️ Applicable Indian Laws') || trimmed.startsWith('### ⚖️')) {
          const body = trimmed.replace(/###\s+⚖️[^\n]*\n?/, '').trim();
          return (
            <div key={idx} className="bg-slate-900/80 border border-white/10 rounded-xl p-4 shadow-sm">
              <div className="flex items-center gap-2 text-blue-300 font-bold text-sm mb-2">
                <Scale className="w-4 h-4 text-blue-400" />
                <span>Applicable Indian Laws &amp; Sections</span>
              </div>
              <div className="text-slate-300 whitespace-pre-wrap space-y-2">{renderInlineFormatting(body)}</div>
            </div>
          );
        }

        if (trimmed.startsWith('### 👣 Step-by-Step Action Plan') || trimmed.startsWith('### 👣')) {
          const body = trimmed.replace(/###\s+👣[^\n]*\n?/, '').trim();
          return (
            <div key={idx} className="bg-emerald-950/30 border border-emerald-500/20 rounded-xl p-4 shadow-sm">
              <div className="flex items-center gap-2 text-emerald-300 font-bold text-sm mb-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Step-by-Step Action Plan</span>
              </div>
              <div className="text-slate-200 whitespace-pre-wrap">{renderInlineFormatting(body)}</div>
            </div>
          );
        }

        if (trimmed.startsWith('### 🛡️ Your Rights') || trimmed.startsWith('### 🛡️')) {
          const body = trimmed.replace(/###\s+🛡️[^\n]*\n?/, '').trim();
          return (
            <div key={idx} className="bg-rose-950/20 border border-rose-500/20 rounded-xl p-4 shadow-sm">
              <div className="flex items-center gap-2 text-rose-300 font-bold text-sm mb-2">
                <AlertCircle className="w-4 h-4 text-rose-400" />
                <span>Your Rights &amp; Vital Cautions</span>
              </div>
              <div className="text-slate-300 whitespace-pre-wrap">{renderInlineFormatting(body)}</div>
            </div>
          );
        }

        return (
          <div key={idx} className="whitespace-pre-wrap">
            {renderInlineFormatting(trimmed)}
          </div>
        );
      })}
    </div>
  );
};
