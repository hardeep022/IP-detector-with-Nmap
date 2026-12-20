import React, { useEffect, useState } from 'react';
import type { Finding, RiskBreakdown, AIAnalysisResult, FindingTechniqueMapping, Evidence } from '../types';
import { api } from '../services/api';
import { SeverityBadge } from '../components/SeverityBadge';
import { AlertTriangle, Bot, Calculator, Filter, Sparkles, X, Search, ArrowUpDown, Shield, ExternalLink, GitFork, Database } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface FindingsPageProps {
  selectedProjectId: number;
}

export const FindingsPage: React.FC<FindingsPageProps> = ({ selectedProjectId }) => {
  const navigate = useNavigate();
  const [findings, setFindings] = useState<Finding[]>([]);
  const [activeSeverity, setActiveSeverity] = useState<string>('ALL');
  const [activeSource, setActiveSource] = useState<string>('ALL');
  const [activeStatus] = useState<string>('ALL');
  const [activeConfidence, setActiveConfidence] = useState<string>('ALL');
  const [sortBy, setSortBy] = useState<string>('risk_score_desc');
  const [searchTerm, setSearchTerm] = useState<string>('');

  // Finding Detail Modal
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);
  const [aiAnalysis, setAiAnalysis] = useState<AIAnalysisResult | null>(null);
  const [aiLoading, setAiLoading] = useState(false);

  // Risk Breakdown Modal
  const [riskBreakdown, setRiskBreakdown] = useState<RiskBreakdown | null>(null);
  const [showRiskModal, setShowRiskModal] = useState(false);

  // MITRE & Evidence inline state
  const [findingMitre, setFindingMitre] = useState<FindingTechniqueMapping[]>([]);
  const [findingEvidence, setFindingEvidence] = useState<Evidence[]>([]);

  const loadFindings = () => {
    api.getProjectFindings(selectedProjectId, {
      severity: activeSeverity,
      status: activeStatus,
      source: activeSource,
      confidence: activeConfidence,
      sort_by: sortBy,
      search: searchTerm || undefined
    }).then((res) => setFindings(res.data));
  };

  useEffect(() => {
    loadFindings();
  }, [selectedProjectId, activeSeverity, activeSource, activeStatus, activeConfidence, sortBy, searchTerm]);

  const openFindingDetail = (f: Finding) => {
    setSelectedFinding(f);
    setAiAnalysis(null);
    // Load MITRE mappings and Evidence for this finding
    api.getFindingMITREMappings(f.id).then(res => setFindingMitre(res.data)).catch(() => setFindingMitre([]));
    api.getEvidence(undefined, undefined, f.id).then(res => setFindingEvidence(res.data)).catch(() => setFindingEvidence([]));
  };

  const runAIAnalysis = (findingId: number) => {
    setAiLoading(true);
    api.analyzeFinding(findingId)
      .then((res) => setAiAnalysis(res.data))
      .catch((err) => console.error('AI Analysis failed:', err))
      .finally(() => setAiLoading(false));
  };

  const openRiskBreakdown = (f: Finding) => {
    api.getRiskBreakdown(f.id).then((res) => {
      setRiskBreakdown(res.data);
      setShowRiskModal(true);
    });
  };

  const renderBar = (val: number, max: number = 100) => {
    const pct = Math.min(Math.max((val / max) * 100, 10), 100);
    return (
      <div className="w-full bg-slate-950 h-3 rounded-full overflow-hidden border border-slate-800 flex">
        <div className="bg-amber-500 h-full transition-all duration-500 rounded-full" style={{ width: `${pct}%` }}></div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <AlertTriangle className="w-5 h-5 text-amber-400" />
            <span>Security Findings</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Discovered vulnerabilities and risk assessment.</p>
        </div>
      </div>

      {/* Risk Calculation Formula Explanation Panel (Based strictly on risk_engine.py) */}
      <div className="bg-[#111622] border border-blue-900/50 p-4 rounded-xl shadow-lg space-y-2">
        <div className="flex items-center space-x-2 text-xs font-bold text-blue-400 uppercase tracking-wider">
          <Calculator className="w-4 h-4 text-blue-400" />
          <span>Transparent Risk Prioritization Formula (1–100)</span>
        </div>
        <p className="text-xs text-slate-300 leading-relaxed">
          Each finding's risk score is calculated deterministically via <code className="bg-slate-900 px-1.5 py-0.5 rounded text-blue-300 font-mono text-[11px]">risk_engine.py</code>:
        </p>
        <div className="bg-slate-950 border border-slate-800/80 p-3 rounded-lg font-mono text-[11px] text-slate-200 space-y-1">
          <div className="text-amber-400 font-bold">
            Risk Score = [(Severity × 40%) + (CVSS × 25%) + (Service Criticality × 20%) + (Confidence × 15%)] × Exposure Factor
          </div>
          <div className="text-slate-400 text-[10px] grid grid-cols-1 md:grid-cols-2 gap-1 pt-1 border-t border-slate-800/60">
            <div>• <strong className="text-slate-300">Severity Weights:</strong> Critical (100), High (75), Medium (50), Low (25)</div>
            <div>• <strong className="text-slate-300">Service Criticality:</strong> SMB/RDP (90), SSH/HTTPS (85), HTTP (80), Other (60)</div>
            <div>• <strong className="text-slate-300">Confidence:</strong> High (100), Medium (80), Low (60)</div>
            <div>• <strong className="text-slate-300">Exposure Multiplier:</strong> External/Lab Scope (1.0x), Internal (0.75x)</div>
          </div>
        </div>
      </div>

      {/* Filter Toolbar & Search */}
      <div className="bg-[#111622] border border-slate-800 p-4 rounded-xl space-y-3 shadow-xl">
        <div className="flex flex-col md:flex-row items-center justify-between gap-3">
          
          {/* Search Box */}
          <div className="relative w-full md:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search findings, title, or host..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          {/* Sort By Dropdown */}
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-300">
            <ArrowUpDown className="w-3.5 h-3.5 text-blue-400" />
            <span>Sort By:</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-blue-400 font-bold focus:outline-none"
            >
              <option value="risk_score_desc">Highest Risk Score</option>
              <option value="newest">Newest Discovery</option>
              <option value="oldest">Oldest Discovery</option>
              <option value="severity">Severity Order</option>
            </select>
          </div>
        </div>

        {/* Multi-Filter Pills */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-800/80 text-xs">
          <div className="flex items-center space-x-1 text-slate-400 font-semibold px-1">
            <Filter className="w-3.5 h-3.5 text-cyan-400" />
            <span>Severity:</span>
          </div>
          {['ALL', 'Critical', 'High', 'Medium', 'Low', 'Informational'].map((sev) => (
            <button
              key={sev}
              onClick={() => setActiveSeverity(sev)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold uppercase transition-all ${
                activeSeverity === sev ? 'bg-blue-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {sev}
            </button>
          ))}

          <div className="flex items-center space-x-1 text-slate-400 font-semibold px-1 pl-3 border-l border-slate-800">
            <span>Confidence:</span>
          </div>
          {['ALL', 'High', 'Medium', 'Low'].map((conf) => (
            <button
              key={conf}
              onClick={() => setActiveConfidence(conf)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold uppercase transition-all ${
                activeConfidence === conf ? 'bg-cyan-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {conf}
            </button>
          ))}

          <div className="flex items-center space-x-1 text-slate-400 font-semibold px-1 pl-3 border-l border-slate-800">
            <span>Source:</span>
          </div>
          {['ALL', 'rule_engine', 'scanner', 'manual', 'SIMULATED'].map((src) => (
            <button
              key={src}
              onClick={() => setActiveSource(src)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-bold uppercase transition-all ${
                activeSource === src ? 'bg-amber-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {src === 'SIMULATED' ? 'SIMULATED DATA' : src}
            </button>
          ))}
        </div>
      </div>

      {/* Findings Table */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl overflow-x-auto shadow-xl">
        <table className="w-full min-w-[920px] text-left text-xs">
          <thead className="bg-slate-900/80 text-slate-400 uppercase font-semibold border-b border-slate-800">
            <tr>
              <th className="p-3.5 whitespace-nowrap">Severity</th>
              <th className="p-3.5 whitespace-nowrap">Finding Title</th>
              <th className="p-3.5 whitespace-nowrap">Target Host</th>
              <th className="p-3.5 whitespace-nowrap">Port / Service</th>
              <th className="p-3.5 whitespace-nowrap">Rule ID</th>
              <th className="p-3.5 whitespace-nowrap">Confidence</th>
              <th className="p-3.5 whitespace-nowrap">Risk Score</th>
              <th className="p-3.5 whitespace-nowrap">Source</th>
              <th className="p-3.5 whitespace-nowrap pr-6">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-200">
            {findings.map((f) => (
              <tr
                key={f.id}
                onClick={() => openFindingDetail(f)}
                className="hover:bg-slate-900/60 cursor-pointer transition-colors"
              >
                <td className="p-3.5 whitespace-nowrap">
                  <SeverityBadge severity={f.severity} size="sm" />
                </td>
                <td className="p-3.5 font-semibold text-white whitespace-nowrap">
                  <div>{f.title}</div>
                </td>
                <td className="p-3.5 font-mono font-bold text-blue-400 whitespace-nowrap">{f.target_host || '192.168.56.10'}</td>
                <td className="p-3.5 font-mono whitespace-nowrap">
                  {f.port_number ? `:${f.port_number} (${f.port_service || 'unknown'})` : 'Host'}
                </td>
                <td className="p-3.5 font-mono text-slate-400 whitespace-nowrap">{f.rule_id || 'REDOPS-MANUAL'}</td>
                <td className="p-3.5 font-mono whitespace-nowrap">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    f.confidence === 'High' ? 'bg-emerald-950 text-emerald-400 border border-emerald-800' : 'bg-slate-800 text-slate-300'
                  }`}>
                    {f.confidence}
                  </span>
                </td>
                <td className="p-3.5 whitespace-nowrap" onClick={(e) => { e.stopPropagation(); openRiskBreakdown(f); }}>
                  <button className="flex items-center space-x-1 px-2.5 py-1 bg-slate-900 hover:bg-slate-800 border border-slate-700 rounded-md font-mono text-xs font-bold text-amber-400">
                    <Calculator className="w-3 h-3" />
                    <span>{f.risk_score}/100</span>
                  </button>
                </td>
                <td className="p-3.5 font-mono whitespace-nowrap">
                  {f.source?.toLowerCase().includes("simulated") ? (
                    <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-400 border border-amber-800 text-[10px] font-bold">
                      [Simulated]
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">
                      {f.source}
                    </span>
                  )}
                </td>
                <td className="p-3.5 whitespace-nowrap pr-6">
                  <span className="px-2.5 py-1 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-bold">
                    {f.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Detailed Finding Modal View */}
      {selectedFinding && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md p-4">
          <div className="bg-[#111622] border border-blue-900/60 rounded-xl max-w-3xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800 bg-slate-900/60">
              <div className="flex items-center space-x-3">
                <SeverityBadge severity={selectedFinding.severity} size="md" />
                <div>
                  <h3 className="text-base font-bold text-white">{selectedFinding.title}</h3>
                  <p className="text-xs text-slate-400 font-mono">
                    Target: {selectedFinding.target_host} &bull; Port: :{selectedFinding.port_number || 'N/A'} ({selectedFinding.port_service || 'N/A'})
                  </p>
                </div>
              </div>
              <button onClick={() => setSelectedFinding(null)} className="p-1.5 text-slate-400 hover:text-white rounded-lg">
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Body */}
            <div className="p-6 overflow-y-auto space-y-5 text-xs text-slate-200">
              {/* Detection Rule Card (Stage 10 Requirement) */}
              <div className="bg-slate-900/80 border border-blue-900/60 p-4 rounded-xl space-y-1 font-mono">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-bold text-blue-400 uppercase tracking-wider">Detection Rule Metadata</span>
                  <span className="px-2 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800 text-[10px]">
                    Rule ID: {selectedFinding.rule_id || 'REDOPS-RULE-001'}
                  </span>
                </div>
                <div className="text-sm font-bold text-white">{selectedFinding.title}</div>
                <div className="text-slate-400 text-[11px]">Source: {selectedFinding.source} &bull; Confidence: {selectedFinding.confidence}</div>
              </div>

              {/* Observed & Flagged Rationale */}
              <div className="space-y-1">
                <h4 className="font-bold text-blue-400 uppercase tracking-wider text-[11px]">1. What was observed?</h4>
                <p className="text-slate-300 leading-relaxed bg-slate-900/40 p-3 rounded-lg border border-slate-800">{selectedFinding.description}</p>
              </div>

              {/* Evidence */}
              <div className="space-y-1">
                <h4 className="font-bold text-slate-400 uppercase tracking-wider text-[11px]">2. Scanner Evidence Artifact</h4>
                <pre className="p-3 bg-slate-950 border border-slate-800 rounded font-mono text-slate-300 text-[11px] overflow-x-auto">
                  {selectedFinding.evidence || 'Scanner proof observation.'}
                </pre>
              </div>

              {/* Impact & Recommendation */}
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-red-950/20 border border-red-900/40 p-3.5 rounded-lg space-y-1">
                  <span className="font-bold text-red-400 uppercase tracking-wider text-[10px]">3. Potential Impact</span>
                  <p className="text-red-200/80 leading-relaxed">{selectedFinding.impact || 'Remote system access or operational degradation.'}</p>
                </div>

                <div className="bg-emerald-950/20 border border-emerald-900/40 p-3.5 rounded-lg space-y-1">
                  <span className="font-bold text-emerald-400 uppercase tracking-wider text-[10px]">4. Recommended Defensive Action</span>
                  <p className="text-emerald-200/90 leading-relaxed">{selectedFinding.recommendation || 'Apply software update or enable host firewall restrictions.'}</p>
                </div>
              </div>

              {/* Relevant MITRE Technique - Hidden for simplified presentation */}
              {false && findingMitre.length > 0 && (
                <div className="space-y-1">
                  <h4 className="font-bold text-purple-400 uppercase tracking-wider text-[11px] flex items-center space-x-1.5">
                    <Shield className="w-3.5 h-3.5" />
                    <span>Relevant MITRE Technique</span>
                  </h4>
                  <div className="space-y-2">
                    {findingMitre.map((m) => (
                      <div key={m.id} className="bg-purple-950/20 border border-purple-900/40 p-3 rounded-lg flex items-center justify-between">
                        <div>
                          <div className="font-bold text-purple-300 text-xs">{m.technique_id} — {m.technique_name || m.name}</div>
                          <div className="text-[10px] text-slate-400">Tactic: {m.tactic} &bull; Confidence: {m.confidence}</div>
                          {m.rationale && <div className="text-[10px] text-slate-400 mt-0.5">{m.rationale}</div>}
                        </div>
                        {m.url && (
                          <a href={m.url} target="_blank" rel="noreferrer" className="text-purple-400 hover:text-purple-300">
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Evidence - Hidden for simplified presentation */}
              {false && findingEvidence.length > 0 && (
                <div className="space-y-1">
                  <h4 className="font-bold text-cyan-400 uppercase tracking-wider text-[11px] flex items-center space-x-1.5">
                    <Database className="w-3.5 h-3.5" />
                    <span>Evidence</span>
                  </h4>
                  {findingEvidence.map((e) => (
                    <div key={e.id} className="bg-slate-900/60 border border-slate-800 p-3 rounded-lg space-y-1">
                      <div className="font-bold text-slate-300 text-[11px]">{e.filename || 'Evidence File'}</div>
                      <pre className="p-2 bg-slate-950 border border-slate-800 rounded font-mono text-slate-300 text-[10px] overflow-x-auto">{e.content}</pre>
                    </div>
                  ))}
                </div>
              )}

              {/* Advanced Analysis Link - Hidden for simplified presentation */}
              {false && (
                <div className="border-t border-slate-800 pt-3">
                  <button
                    onClick={() => { setSelectedFinding(null); navigate('/attack-surface'); }}
                    className="flex items-center space-x-2 px-3 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-300 hover:text-white transition-all"
                  >
                    <GitFork className="w-4 h-4 text-indigo-400" />
                    <span>View Advanced Analysis (Attack Surface Graph)</span>
                  </button>
                </div>
              )}

              {/* AI Security Section */}
              <div className="border-t border-slate-800 pt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Bot className="w-5 h-5 text-blue-400" />
                    <span className="font-bold text-white text-sm">AI Security Analyst Insight</span>
                  </div>
                  <button
                    onClick={() => runAIAnalysis(selectedFinding.id)}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30"
                  >
                    <Sparkles className="w-4 h-4" />
                    <span>ANALYZE WITH AI</span>
                  </button>
                </div>

                {aiLoading && (
                  <div className="py-8 text-center text-blue-400 font-mono">
                    <Sparkles className="w-6 h-6 animate-spin mx-auto mb-2" />
                    Generating automated security analysis...
                  </div>
                )}

                {aiAnalysis && (
                  <div className="bg-slate-900/80 border border-blue-900/80 rounded-xl p-4 space-y-3">
                    <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                      <span className="px-2.5 py-0.5 rounded bg-blue-950 text-blue-400 border border-blue-800 text-[10px] font-bold uppercase tracking-wider">
                        AI-GENERATED ANALYSIS — DEMO
                      </span>
                      <span className="text-[10px] text-slate-400 font-mono">Provider: {aiAnalysis.provider}</span>
                    </div>

                    <div className="space-y-1">
                      <span className="font-bold text-slate-300">Executive Summary</span>
                      <p className="text-slate-200">{aiAnalysis.summary}</p>
                    </div>

                    <div className="space-y-1">
                      <span className="font-bold text-amber-400">Why It Matters</span>
                      <p className="text-amber-200/90">{aiAnalysis.why_it_matters}</p>
                    </div>

                    <div className="space-y-1">
                      <span className="font-bold text-emerald-400">Remediation Steps</span>
                      <p className="text-emerald-200/90 whitespace-pre-line">{aiAnalysis.recommendation}</p>
                    </div>

                    <div className="bg-blue-950/40 p-2.5 rounded border border-blue-900 text-blue-300">
                      <strong>Suggested Investigation Next Step: </strong> {aiAnalysis.next_step}
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Footer */}
            <div className="px-6 py-3 border-t border-slate-800 bg-slate-900/60 flex justify-end">
              <button
                onClick={() => setSelectedFinding(null)}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-lg text-xs"
              >
                Close Finding Detail
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Visual Risk Breakdown UI Modal (Stage 11 Requirement) */}
      {showRiskModal && riskBreakdown && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <div className="bg-[#111622] border border-slate-800 rounded-xl max-w-lg w-full p-6 space-y-5 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <Calculator className="w-5 h-5 text-amber-400" />
                <h3 className="text-sm font-bold text-white">Transparent Risk Score Breakdown</h3>
              </div>
              <button onClick={() => setShowRiskModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="text-center py-4 bg-slate-950 border border-slate-800 rounded-xl">
              <div className="text-xs uppercase font-bold text-slate-400">Calculated Risk Score</div>
              <div className="text-4xl font-black text-amber-400 font-mono mt-1">
                {riskBreakdown.final_risk_score} <span className="text-sm font-normal text-slate-500">/ 100 ({riskBreakdown.risk_level})</span>
              </div>
            </div>

            {/* Graphical Progress Bars */}
            <div className="space-y-3 font-mono text-xs">
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-semibold">Severity ({riskBreakdown.severity})</span>
                  <span className="text-slate-400">{riskBreakdown.severity_weight} / 100</span>
                </div>
                {renderBar(riskBreakdown.severity_weight)}
              </div>

              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-semibold">Exposure ({riskBreakdown.exposure_level})</span>
                  <span className="text-slate-400">Factor x{riskBreakdown.exposure_weight}</span>
                </div>
                {renderBar(riskBreakdown.exposure_weight * 100)}
              </div>

              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-semibold">Confidence ({riskBreakdown.confidence_score}%)</span>
                  <span className="text-slate-400">{riskBreakdown.confidence_score} / 100</span>
                </div>
                {renderBar(riskBreakdown.confidence_score)}
              </div>

              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-slate-300 font-semibold">Service Impact</span>
                  <span className="text-slate-400">{riskBreakdown.service_importance} / 100</span>
                </div>
                {renderBar(riskBreakdown.service_importance)}
              </div>
            </div>

            {/* Official Disclaimer (Stage 11 Requirement) */}
            <div className="p-3 bg-amber-950/40 border border-amber-900/60 rounded-lg text-amber-300 text-xs font-sans font-semibold">
              "This score is an internal RedOps AI prioritization score and is not an official CVSS score."
            </div>

            <div className="flex justify-end pt-1">
              <button
                onClick={() => setShowRiskModal(false)}
                className="px-4 py-2 bg-slate-800 text-slate-300 text-xs font-semibold rounded-lg hover:bg-slate-700"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
