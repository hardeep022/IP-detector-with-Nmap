import React, { useEffect, useState } from 'react';
import type { Finding, AIAnalysisResult, ProjectAISummary, AIQuestionResponse } from '../types';
import { api } from '../services/api';
import { SeverityBadge } from '../components/SeverityBadge';
import { Bot, Sparkles, RefreshCw, FileText, Send, X } from 'lucide-react';

interface AIAnalystPageProps {
  selectedProjectId: number;
}

export const AIAnalystPage: React.FC<AIAnalystPageProps> = ({ selectedProjectId }) => {
  const [findings, setFindings] = useState<Finding[]>([]);
  const [selectedFindingId, setSelectedFindingId] = useState<number>(0);
  
  // AI Analysis & History
  const [analysis, setAnalysis] = useState<AIAnalysisResult | null>(null);
  const [history, setHistory] = useState<AIAnalysisResult[]>([]);
  const [selectedHistoryIndex, setSelectedHistoryIndex] = useState<number>(0);
  const [loading, setLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');

  // Interactive Question & Project Summary
  const [question, setQuestion] = useState('');
  const [qaResponse, setQaResponse] = useState<AIQuestionResponse | null>(null);
  const [qaLoading, setQaLoading] = useState(false);
  const [projectSummary, setProjectSummary] = useState<ProjectAISummary | null>(null);

  useEffect(() => {
    api.getProjectFindings(selectedProjectId).then((res) => {
      setFindings(res.data);
      if (res.data.length > 0 && selectedFindingId === 0) {
        setSelectedFindingId(res.data[0].id);
      }
    });
  }, [selectedProjectId]);

  const activeFinding = findings.find((f) => f.id === selectedFindingId);

  const loadFindingAnalysisHistory = (findingId: number) => {
    api.getFindingAIHistory(findingId).then((res) => {
      setHistory(res.data);
      if (res.data.length > 0) {
        setAnalysis(res.data[0]);
        setSelectedHistoryIndex(0);
      } else {
        setAnalysis(null);
      }
    });
  };

  useEffect(() => {
    if (selectedFindingId) {
      loadFindingAnalysisHistory(selectedFindingId);
      setQaResponse(null);
    }
  }, [selectedFindingId]);

  const runAnalysis = () => {
    if (!selectedFindingId) return;
    setLoading(true);
    setStatusMsg("Executing AI Security Analyst analysis...");
    api.analyzeFinding(selectedFindingId)
      .then((res) => {
        setAnalysis(res.data);
        setStatusMsg("✓ AI Analysis completed successfully.");
        loadFindingAnalysisHistory(selectedFindingId);
      })
      .catch((err) => {
        setStatusMsg(`Analysis Error: ${err.response?.data?.detail || err.message}`);
      })
      .finally(() => setLoading(false));
  };

  const regenerateAnalysis = () => {
    if (!selectedFindingId) return;
    setLoading(true);
    setStatusMsg("Regenerating new AI analysis version...");
    api.regenerateAIAnalysis(selectedFindingId)
      .then((res) => {
        setAnalysis(res.data);
        setStatusMsg("✓ New AI Analysis version generated and stored in history.");
        loadFindingAnalysisHistory(selectedFindingId);
      })
      .catch((err) => {
        setStatusMsg(`Regeneration Error: ${err.response?.data?.detail || err.message}`);
      })
      .finally(() => setLoading(false));
  };

  const handleAskQuestion = (qText?: string) => {
    const query = qText || question;
    if (!query.trim()) return;

    setQaLoading(true);
    api.askAIQuestion(selectedProjectId, query)
      .then((res) => {
        setQaResponse(res.data);
        setQuestion('');
      })
      .catch((err) => {
        alert(`Q&A Error: ${err.response?.data?.detail || err.message}`);
      })
      .finally(() => setQaLoading(false));
  };

  const handleFetchProjectSummary = () => {
    setLoading(true);
    api.getProjectAISummary(selectedProjectId)
      .then((res) => setProjectSummary(res.data))
      .catch((err) => alert(`Project Summary Error: ${err.message}`))
      .finally(() => setLoading(false));
  };

  const handleAcceptAISeverity = (newSev: string) => {
    if (!activeFinding) return;
    api.updateFinding(activeFinding.id, { severity: newSev as Finding['severity'] }).then(() => {
      alert(`Finding severity updated to '${newSev}'.`);
      api.getProjectFindings(selectedProjectId).then(res => setFindings(res.data));
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Bot className="w-5 h-5 text-blue-400" />
            <span>AI Security Analyst</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">AI-powered security analysis and recommendations.</p>
        </div>

        {/* Actions - Hidden for simplified viva flow */}
        {false && (
          <div className="flex items-center space-x-3">
            <button
              onClick={handleFetchProjectSummary}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30 transition-all"
            >
              <FileText className="w-4 h-4" />
              <span>Summarize Project</span>
            </button>
          </div>
        )}
      </div>

      {/* Project Summary Modal Banner if loaded */}
      {projectSummary && (
        <div className="bg-[#111622] border border-blue-900/80 rounded-xl p-5 space-y-3 shadow-2xl">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-blue-400" />
              <span>Project Executive AI Summary</span>
            </h3>
            <button onClick={() => setProjectSummary(null)} className="text-slate-400 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
          <p className="text-xs text-slate-200">{projectSummary.executive_summary}</p>
          <div className="grid grid-cols-2 gap-3 text-xs font-mono">
            <div className="p-3 bg-slate-950 rounded border border-slate-800 space-y-1">
              <strong className="text-amber-400 block text-[11px]">Top Observations:</strong>
              {projectSummary.most_important_observations.map((obs, i) => (
                <div key={i} className="text-slate-300">&bull; {obs}</div>
              ))}
            </div>
            <div className="p-3 bg-slate-950 rounded border border-slate-800 space-y-1">
              <strong className="text-emerald-400 block text-[11px]">Recommended Priorities:</strong>
              {projectSummary.recommended_priorities.map((pri, i) => (
                <div key={i} className="text-slate-300">&bull; {pri}</div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 3-Panel Layout (Section 21 Requirement) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Panel 1: Left Finding Selector (3 cols) */}
        <div className="lg:col-span-3 bg-[#111622] border border-slate-800 rounded-xl p-4 space-y-3 shadow-xl h-[700px] flex flex-col">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Select Finding to Analyze</h3>
          <div className="space-y-2 overflow-y-auto flex-1 pr-1">
            {findings.map((f) => (
              <button
                key={f.id}
                onClick={() => setSelectedFindingId(f.id)}
                className={`w-full text-left p-3 rounded-lg border transition-all ${
                  selectedFindingId === f.id
                    ? 'bg-blue-950/80 border-blue-600/80 text-white'
                    : 'bg-slate-900/40 border-slate-800 text-slate-400 hover:text-slate-200'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <SeverityBadge severity={f.severity} size="sm" />
                  <span className="font-mono text-[10px] text-amber-400">{f.risk_score}/100</span>
                </div>
                <div className="text-xs font-bold truncate text-slate-100">{f.title}</div>
                <div className="text-[10px] text-slate-400 font-mono mt-1">Host: {f.target_host}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Panel 2: Center AI Conversation & Analysis (6 cols) */}
        <div className="lg:col-span-6 bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-5 shadow-xl min-h-[700px] flex flex-col justify-between">
          {activeFinding ? (
            <div className="space-y-5 overflow-y-auto flex-1 pr-1">
              
              {/* Header & Controls */}
              <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                <div>
                  <div className="flex items-center space-x-2">
                    <SeverityBadge severity={activeFinding.severity} size="sm" />
                    <h3 className="text-base font-bold text-white">{activeFinding.title}</h3>
                  </div>
                </div>

                <div className="flex items-center space-x-2">
                  {/* Regenerate button hidden - only latest analysis presented */}
                  {false && history.length > 0 && (
                    <button
                      onClick={regenerateAnalysis}
                      disabled={loading}
                      className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold text-xs rounded-lg flex items-center space-x-1 border border-slate-700"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                      <span>REGENERATE</span>
                    </button>
                  )}

                  <button
                    onClick={runAnalysis}
                    disabled={loading}
                    className="px-4 py-1.5 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30"
                  >
                    <Sparkles className="w-4 h-4" />
                    <span>ANALYZE WITH AI</span>
                  </button>
                </div>
              </div>

              {/* History Tabs Selector - Hidden for simplified presentation */}
              {false && history.length > 1 && (
                <div className="flex items-center space-x-2 font-mono text-xs border-b border-slate-800 pb-2">
                  <span className="text-slate-400">Analysis Version History:</span>
                  {history.map((h, idx) => (
                    <button
                      key={h.id}
                      onClick={() => { setAnalysis(h); setSelectedHistoryIndex(idx); }}
                      className={`px-2.5 py-0.5 rounded text-[11px] font-bold ${
                        selectedHistoryIndex === idx
                          ? 'bg-blue-600 text-white'
                          : 'bg-slate-900 text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      Version #{history.length - idx} {h.is_latest ? '(Latest)' : ''}
                    </button>
                  ))}
                </div>
              )}

              {statusMsg && (
                <div className="p-2.5 bg-slate-950 border border-blue-900 text-blue-300 text-xs font-mono rounded-lg">
                  {statusMsg}
                </div>
              )}

              {loading ? (
                <div className="py-24 text-center space-y-3">
                  <Sparkles className="w-8 h-8 text-blue-500 animate-spin mx-auto" />
                  <p className="text-xs font-semibold text-blue-400 font-mono">Synthesizing threat evidence and patch recommendations...</p>
                </div>
              ) : analysis ? (
                <div className="space-y-4 text-xs">
                  
                  {/* Badge Header & Human Verification Disclaimer */}
                  <div className="flex items-center justify-between bg-slate-950 border border-slate-800 p-3 rounded-lg font-mono">
                    <span className={`px-2.5 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider border ${
                      activeFinding.target_ip === '203.0.113.10' || activeFinding.source === 'demo'
                        ? 'bg-amber-950 text-amber-400 border-amber-800'
                        : 'bg-emerald-950 text-emerald-400 border-emerald-800'
                    }`}>
                      {activeFinding.target_ip === '203.0.113.10' || activeFinding.source === 'demo'
                        ? 'SIMULATED AI ANALYSIS'
                        : 'AI-ASSISTED ANALYSIS — LIVE LAB TARGET'}
                    </span>
                    <span className="text-[10px] text-amber-400 font-bold">Human verification required.</span>
                  </div>

                  {/* 1. Executive Summary */}
                  <div className="bg-slate-900/60 border border-slate-800 p-4 rounded-lg space-y-1">
                    <span className="font-bold text-blue-400 uppercase tracking-wider text-[10px]">1. Executive Summary</span>
                    <p className="text-slate-200 leading-relaxed">{analysis.summary}</p>
                  </div>

                  {/* 2. What We Actually Observed (Strict Factuality) */}
                  <div className="bg-slate-950 border border-cyan-900/60 p-4 rounded-lg space-y-1.5">
                    <div className="flex items-center space-x-2">
                      <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                      <span className="font-bold text-cyan-400 uppercase tracking-wider text-[10px] font-mono">2. What We Actually Observed (Observed Fact)</span>
                    </div>
                    <p className="text-cyan-100/90 leading-relaxed font-mono text-[11px] pl-4 border-l-2 border-cyan-800/80">
                      {analysis.observed_fact || analysis.evidence_interpretation || `TCP port ${activeFinding.port_number || 80} verified open on target host during authorized reconnaissance.`}
                    </p>
                  </div>

                  {/* 3. Real-World Story Example */}
                  <div className="bg-amber-950/20 border border-amber-900/50 p-4 rounded-lg space-y-1.5">
                    <div className="flex items-center space-x-2">
                      <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                      <span className="font-bold text-amber-400 uppercase tracking-wider text-[10px] font-mono">3. Real-World Story Example (Educational Context)</span>
                    </div>
                    <p className="text-amber-100/90 leading-relaxed text-xs pl-4 border-l-2 border-amber-700/80 italic">
                      {analysis.real_world_example || "Consider a typical business environment where exposed network services allow unauthorized probing if perimeter firewall controls are not enforced."}
                    </p>
                  </div>

                  {/* 4. Why It Matters & Hypothetical Attack Scenario */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div className="bg-slate-950 border border-purple-900/60 p-3.5 rounded-lg space-y-1">
                      <span className="font-bold text-purple-400 uppercase tracking-wider text-[10px] font-mono">4. Why It Matters</span>
                      <p className="text-purple-100/90 leading-relaxed text-[11px]">
                        {analysis.why_it_matters}
                      </p>
                    </div>

                    <div className="bg-slate-950 border border-pink-900/60 p-3.5 rounded-lg space-y-1">
                      <span className="font-bold text-pink-400 uppercase tracking-wider text-[10px] font-mono">5. Hypothetical Attack Scenario</span>
                      <p className="text-pink-100/90 leading-relaxed text-[11px] italic">
                        {analysis.hypothetical_attack_scenario || "An attacker could detect the service, probe for authentication weaknesses, and potentially attempt unauthorized access."}
                      </p>
                    </div>
                  </div>

                  {/* 5. Potential Business Impact */}
                  <div className="bg-red-950/20 border border-red-900/40 p-3.5 rounded-lg space-y-1">
                    <span className="font-bold text-red-400 uppercase tracking-wider text-[10px]">6. Potential Business Impact</span>
                    <p className="text-red-200/90 leading-relaxed text-xs">
                      {analysis.business_impact || analysis.impact}
                    </p>
                  </div>

                  {/* 6. What Was NOT Proven (Factuality Guarantee) */}
                  <div className="bg-emerald-950/30 border border-emerald-800/80 p-3.5 rounded-lg space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                      <span className="font-bold text-emerald-400 uppercase tracking-wider text-[10px] font-mono">7. What Was NOT Proven (Factuality Guarantee)</span>
                    </div>
                    <p className="text-emerald-200/90 text-xs pl-4 border-l-2 border-emerald-600">
                      {analysis.what_was_not_proven || "This assessment did NOT demonstrate successful exploitation, credential theft, unauthorized access, or lateral movement."}
                    </p>
                  </div>

                  {/* 7. Recommended Action */}
                  <div className="bg-emerald-950/20 border border-emerald-900/40 p-3.5 rounded-lg space-y-1">
                    <span className="font-bold text-emerald-400 uppercase tracking-wider text-[10px]">8. Recommended Action & Defensive Hardening</span>
                    <p className="text-emerald-200/90 whitespace-pre-line leading-relaxed text-xs">{analysis.recommendation}</p>
                  </div>

                  {/* 8. AI Severity Review Control */}
                  <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl space-y-3 font-mono">
                    <div className="flex items-center justify-between">
                      <span className="text-slate-300 font-bold text-xs">Human Severity Review Control</span>
                      <span className="text-[10px] text-slate-400">Rule Severity: <strong className="text-white">{activeFinding.severity}</strong></span>
                    </div>

                    <div className="flex items-center justify-between bg-slate-900 p-3 rounded-lg border border-slate-800">
                      <div>
                        <div className="text-[10px] text-slate-400">AI Suggested Assessment:</div>
                        <div className="text-xs font-bold text-amber-400">{analysis.suggested_severity || activeFinding.severity}</div>
                        <div className="text-[10px] text-slate-400 mt-0.5">{analysis.severity_reason || 'Evaluated based on protocol vulnerability parameters.'}</div>
                      </div>

                      <div className="flex space-x-2">
                        <button
                          onClick={() => alert("Rule severity maintained.")}
                          className="px-3 py-1 bg-slate-800 text-slate-300 rounded text-[11px] font-bold"
                        >
                          Keep Rule Severity
                        </button>
                        {analysis.suggested_severity && analysis.suggested_severity !== activeFinding.severity && (
                          <button
                            onClick={() => handleAcceptAISeverity(analysis.suggested_severity!)}
                            className="px-3 py-1 bg-amber-600 text-white rounded text-[11px] font-bold"
                          >
                            Accept AI Suggestion
                          </button>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* 9. Next Step & Limitations */}
                  <div className="bg-blue-950/20 border border-blue-900/40 p-3.5 rounded-lg text-blue-300">
                    <strong>Suggested Next Step: </strong> {analysis.next_step}
                  </div>

                  {analysis.limitations && analysis.limitations.length > 0 && (
                    <div className="p-3 bg-slate-950 border border-slate-800 rounded-lg text-[10px] font-mono text-slate-400 space-y-0.5">
                      <strong className="text-slate-300 block">Analysis Boundaries & Limitations:</strong>
                      {analysis.limitations.map((lim, idx) => (
                        <div key={idx}>&bull; {lim}</div>
                      ))}
                    </div>
                  )}

                </div>
              ) : (
                <div className="py-24 text-center text-slate-500 text-xs">
                  Click <strong>ANALYZE WITH AI</strong> above to correlate finding evidence.
                </div>
              )}

              {/* Interactive Q&A Response Section */}
              {qaResponse && (
                <div className="bg-slate-900/90 border border-cyan-900/80 p-4 rounded-xl space-y-2 font-mono text-xs">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                    <span className="font-bold text-cyan-400 flex items-center space-x-1.5">
                      <Bot className="w-4 h-4 text-cyan-400" />
                      <span>Analyst Q&A Response</span>
                    </span>
                    <button onClick={() => setQaResponse(null)} className="text-slate-400 hover:text-white">
                      <X className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <p className="text-slate-200">{qaResponse.answer}</p>
                </div>
              )}

            </div>
          ) : (
            <div className="py-24 text-center text-slate-500 text-xs">No findings available.</div>
          )}

          {/* Bottom Interactive Q&A Bar (Section 14 & 21 Requirement) */}
          <div className="pt-3 border-t border-slate-800/80 space-y-2">
            <div className="flex flex-wrap gap-1.5">
              <button onClick={() => handleAskQuestion("Explain the highest-risk finding.")} className="px-2 py-1 bg-slate-900 text-blue-300 border border-slate-800 rounded text-[10px] font-mono hover:bg-slate-800">
                [Explain Finding]
              </button>
              <button onClick={() => handleAskQuestion("What services contribute most to the attack surface?")} className="px-2 py-1 bg-slate-900 text-cyan-300 border border-slate-800 rounded text-[10px] font-mono hover:bg-slate-800">
                [Attack Surface]
              </button>
              <button onClick={() => handleAskQuestion("Which findings should be investigated first?")} className="px-2 py-1 bg-slate-900 text-amber-300 border border-slate-800 rounded text-[10px] font-mono hover:bg-slate-800">
                [Prioritize Findings]
              </button>
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleAskQuestion()}
                placeholder="Ask AI Analyst a question about project posture..."
                className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white font-mono focus:border-blue-500 focus:outline-none"
              />
              <button
                onClick={() => handleAskQuestion()}
                disabled={qaLoading}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1"
              >
                <Send className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Panel 3: Right Context Panel (3 cols) */}
        <div className="lg:col-span-3 bg-[#111622] border border-slate-800 rounded-xl p-4 space-y-4 shadow-xl h-[700px] overflow-y-auto text-xs font-mono">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider font-sans">Context Metadata</h3>

          {activeFinding ? (
            <div className="space-y-4">
              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">TARGET HOST</span>
                <div className="font-bold text-blue-400">{activeFinding.target_host}</div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">SEVERITY & RISK</span>
                <div className="flex items-center justify-between">
                  <SeverityBadge severity={activeFinding.severity} size="sm" />
                  <strong className="text-amber-400">{activeFinding.risk_score}/100</strong>
                </div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">DETECTION RULE</span>
                <div className="font-bold text-cyan-400">{activeFinding.rule_id || 'REDOPS-RULE-001'}</div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">SCANNER EVIDENCE</span>
                <div className="text-[11px] text-slate-300 p-2.5 bg-slate-900 rounded font-mono leading-relaxed whitespace-pre-wrap break-words break-all border border-slate-800 max-h-48 overflow-y-auto">
                  {activeFinding.evidence || 'Nmap TCP observation.'}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-slate-500">No context available.</div>
          )}
        </div>

      </div>
    </div>
  );
};
