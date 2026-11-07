import React, { useState } from 'react';
import { ShieldAlert, X } from 'lucide-react';

export const DisclaimerBanner: React.FC = () => {
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <div className="relative mb-6 rounded-xl bg-slate-900/60 border border-amber-500/25 px-4 py-2.5 text-xs text-slate-300 backdrop-blur-md shadow-sm transition-all duration-300">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="p-1 rounded-md bg-amber-500/10 text-amber-400 shrink-0">
            <ShieldAlert className="w-3.5 h-3.5" />
          </div>
          <p className="text-[11px] sm:text-xs text-slate-300 leading-normal truncate sm:whitespace-normal">
            <strong className="text-amber-300 uppercase tracking-wider text-[10px] mr-1.5 font-bold">
              Research Prototype Notice:
            </strong>
            Statutory grounding is based on authoritative <span className="text-white font-medium">India Code</span> legislation. This system aids legal research and does <strong className="text-amber-200">not</strong> constitute qualified legal advice. Consult an advocate for legal counsel.
          </p>
        </div>
        <button
          onClick={() => setDismissed(true)}
          className="p-1 text-slate-500 hover:text-slate-300 hover:bg-white/5 rounded-md transition-colors shrink-0"
          title="Dismiss notice"
        >
          <X className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
};
