import React, { useState } from 'react';
import { Bot, ShieldAlert, Cpu, Sparkles, X } from 'lucide-react';
import type { Finding, AIAnalysisResult } from '../types';
import { api } from '../services/api';

interface AIAnalystModalProps {
  isOpen: boolean;
  onClose: () => void;
  finding: Finding | null;
}

export const AIAnalystModal: React.FC<AIAnalystModalProps> = ({ isOpen, onClose, finding }) => {
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState<AIAnalysisResult | null>(null);

  React.useEffect(() => {
    if (isOpen && finding) {
      setLoading(true);
      api.analyzeFinding(finding.id)
        .then((res) => setAnalysis(res.data))
        .catch((err) => console.error('AI Analysis failed:', err))
        .finally(() => setLoading(false));
    } else {
      setAnalysis(null);
    }
  }, [isOpen, finding]);

  if (!isOpen || !finding) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md p-4">
      <div className="bg-[#111622] border border-blue-800/60 rounded-xl max-w-3xl w-full max-h-[90vh] flex flex-col shadow-2xl shadow-blue-950/60 overflow-hidden">
        
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800 bg-slate-900/60">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-600/20 border border-blue-500/40 rounded-lg text-blue-400">
              <Bot className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-base font-bold text-slate-100">AI Security Analyst Insight</h3>
                {analysis?.is_mock ? (
                  <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                    Offline Security Analyst Engine
                  </span>
                ) : (
                  <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800">
                    Live API Provider
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400 truncate max-w-md">{finding.title}</p>
            </div>
          </div>
          <button onClick={onClose} className="p-1.5 text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-6 flex-1 text-sm">
          {loading ? (
            <div className="py-16 flex flex-col items-center justify-center space-y-3">
              <Sparkles className="w-8 h-8 text-blue-500 animate-spin" />
              <p className="text-xs font-semibold text-blue-400">Correlating evidence & threat metrics...</p>
            </div>
          ) : analysis ? (
            <>
              {/* Executive Summary */}
              <div className="bg-slate-900/60 border border-slate-800 rounded-lg p-4 space-y-2">
                <div className="flex items-center space-x-2 text-xs font-bold text-blue-400 uppercase tracking-wider">
                  <Cpu className="w-4 h-4" />
                  <span>Executive Explanation</span>
                </div>
                <p className="text-slate-200 leading-relaxed text-xs">{analysis.executive_explanation}</p>
              </div>

              {/* Why it Matters & Potential Impact Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-amber-950/20 border border-amber-900/40 rounded-lg p-4 space-y-2">
                  <div className="flex items-center space-x-2 text-xs font-bold text-amber-400 uppercase tracking-wider">
                    <ShieldAlert className="w-4 h-4" />
                    <span>Why It Matters</span>
                  </div>
                  <p className="text-amber-200/80 text-xs leading-relaxed">{analysis.why_it_matters}</p>
                </div>

                <div className="bg-red-950/20 border border-red-900/40 rounded-lg p-4 space-y-2">
                  <div className="flex items-center space-x-2 text-xs font-bold text-red-400 uppercase tracking-wider">
                    <ShieldAlert className="w-4 h-4" />
                    <span>Potential Impact</span>
                  </div>
                  <p className="text-red-200/80 text-xs leading-relaxed">{analysis.potential_impact}</p>
                </div>
              </div>

              {/* Evidence Interpretation */}
              <div className="bg-slate-950/80 border border-slate-800 rounded-lg p-4 space-y-2 font-mono text-xs">
                <div className="flex items-center space-x-2 text-xs font-bold text-slate-400 uppercase tracking-wider font-sans">
                  <span>Evidence Correlation</span>
                </div>
                <div className="bg-black/50 p-3 rounded text-slate-300 overflow-x-auto">
                  {analysis.evidence_interpretation}
                </div>
              </div>

              {/* Recommended Remediation */}
              <div className="bg-emerald-950/20 border border-emerald-900/40 rounded-lg p-4 space-y-2">
                <div className="flex items-center space-x-2 text-xs font-bold text-emerald-400 uppercase tracking-wider">
                  <span>Recommended Defensive Remediation</span>
                </div>
                <div className="text-emerald-200/90 text-xs whitespace-pre-line leading-relaxed">
                  {analysis.recommended_remediation}
                </div>
              </div>

              {/* Next Step */}
              <div className="bg-blue-950/20 border border-blue-900/40 rounded-lg p-4 space-y-1">
                <span className="text-[11px] font-bold text-blue-400 uppercase tracking-wider">Suggested Investigation Next Step</span>
                <p className="text-blue-200 text-xs">{analysis.suggested_next_step}</p>
              </div>
            </>
          ) : null}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-slate-800 bg-slate-900/60 flex items-center justify-between text-xs text-slate-400">
          <span>Non-destructive Defensive Recommendations</span>
          <button onClick={onClose} className="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-lg">
            Close Panel
          </button>
        </div>
      </div>
    </div>
  );
};
