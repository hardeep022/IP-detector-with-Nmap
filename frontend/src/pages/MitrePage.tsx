import React, { useEffect, useState } from 'react';
import type { ProjectMITRESummary, MITRETechnique } from '../types';
import { api } from '../services/api';
import { Shield, Search, ExternalLink, Info, X, AlertTriangle, Cpu } from 'lucide-react';

interface MitrePageProps {
  selectedProjectId: number;
}

export const MitrePage: React.FC<MitrePageProps> = ({ selectedProjectId }) => {
  const [summary, setSummary] = useState<ProjectMITRESummary | null>(null);
  const [allTechniques, setAllTechniques] = useState<MITRETechnique[]>([]);
  const [selectedTactic, setSelectedTactic] = useState<string>('ALL');
  const [selectedConfidence, setSelectedConfidence] = useState<string>('ALL');
  const [selectedSource, setSelectedSource] = useState<string>('ALL');
  const [search, setSearch] = useState<string>('');

  // Technique detail modal state
  const [selectedTechniqueId, setSelectedTechniqueId] = useState<string | null>(null);
  const [techniqueDetail, setTechniqueDetail] = useState<any | null>(null);

  useEffect(() => {
    api.getProjectMITRESummary(selectedProjectId).then(res => setSummary(res.data));
    api.getMITRETechniques().then(res => setAllTechniques(res.data));
  }, [selectedProjectId]);

  const viewTechniqueDetail = (techId: string) => {
    setSelectedTechniqueId(techId);
    api.getMITRETechniqueDetail(techId).then(res => setTechniqueDetail(res.data));
  };

  const mappings = summary?.mappings || [];

  const filteredMappings = mappings.filter(m => {
    if (selectedTactic !== 'ALL' && m.tactic !== selectedTactic) return false;
    if (selectedConfidence !== 'ALL' && m.confidence !== selectedConfidence) return false;
    if (selectedSource !== 'ALL' && m.mapping_source !== selectedSource) return false;
    if (search.trim()) {
      const q = search.toLowerCase();
      return (
        m.technique_id.toLowerCase().includes(q) ||
        (m.technique_name || '').toLowerCase().includes(q) ||
        (m.finding_title || '').toLowerCase().includes(q) ||
        m.tactic.toLowerCase().includes(q)
      );
    }
    return true;
  });

  const tacticsList = Array.from(new Set(allTechniques.map(t => t.tactic)));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Shield className="w-5 h-5 text-blue-400" />
            <span>MITRE ATT&CK Threat Mapping Register</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Curated educational ATT&CK technique mapping for authorized lab findings and observations.</p>
        </div>
        <span className="px-3 py-1 rounded-full bg-blue-950 text-blue-400 border border-blue-800 text-xs font-mono font-bold">
          EDUCATIONAL SUBSET — NON-EXPLOITABLE
        </span>
      </div>

      {/* Disclaimer Banner (Section 13 Requirement) */}
      <div className="p-3 bg-slate-900/80 border border-amber-900/60 rounded-xl text-xs text-amber-300 flex items-center space-x-2">
        <Info className="w-4 h-4 text-amber-400 shrink-0" />
        <span>
          <strong>Notice:</strong> MITRE ATT&CK mappings represent <em>Relevant ATT&CK Techniques</em> associated with enumerated service posture — not proof that an attack technique was executed.
        </span>
      </div>

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-[#111622] border border-slate-800 rounded-xl p-5 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-xs text-slate-400 block">Mapped Techniques</span>
            <span className="text-2xl font-bold font-mono text-cyan-400">{summary?.mapped_techniques || 0}</span>
          </div>
          <Shield className="w-8 h-8 text-cyan-500/20" />
        </div>

        <div className="bg-[#111622] border border-slate-800 rounded-xl p-5 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-xs text-slate-400 block">Tactics Represented</span>
            <span className="text-2xl font-bold font-mono text-amber-400">{summary?.tactics_represented || 0}</span>
          </div>
          <Cpu className="w-8 h-8 text-amber-500/20" />
        </div>

        <div className="bg-[#111622] border border-slate-800 rounded-xl p-5 shadow-xl flex items-center justify-between">
          <div>
            <span className="text-xs text-slate-400 block">Findings With Mappings</span>
            <span className="text-2xl font-bold font-mono text-blue-400">{summary?.findings_with_mappings || 0}</span>
          </div>
          <AlertTriangle className="w-8 h-8 text-blue-500/20" />
        </div>
      </div>

      {/* Toolbar & Filters */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-4 space-y-4 shadow-xl">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          
          <div className="relative w-full md:w-72">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search techniques or findings..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-white focus:outline-none"
            />
          </div>

          <div className="flex items-center space-x-3 w-full md:w-auto">
            {/* Tactic filter */}
            <select
              value={selectedTactic}
              onChange={(e) => setSelectedTactic(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-300 font-mono"
            >
              <option value="ALL">All Tactics</option>
              {tacticsList.map(t => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>

            {/* Confidence filter */}
            <select
              value={selectedConfidence}
              onChange={(e) => setSelectedConfidence(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-300 font-mono"
            >
              <option value="ALL">All Confidence</option>
              <option value="High">High Confidence</option>
              <option value="Medium">Medium Confidence</option>
              <option value="Low">Low Confidence</option>
            </select>

            {/* Source filter */}
            <select
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-300 font-mono"
            >
              <option value="ALL">All Sources</option>
              <option value="rule">Rule-based</option>
              <option value="manual">Manual</option>
              <option value="ai">AI-suggested</option>
            </select>
          </div>

        </div>

        {/* Mappings Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-900 text-slate-400 uppercase border-b border-slate-800">
              <tr>
                <th className="p-3">Technique ID</th>
                <th className="p-3">Technique Name</th>
                <th className="p-3">Tactic</th>
                <th className="p-3">Associated Finding</th>
                <th className="p-3">Confidence</th>
                <th className="p-3">Source</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              {filteredMappings.length > 0 ? (
                filteredMappings.map((m) => (
                  <tr key={m.id} className="hover:bg-slate-900/40">
                    <td className="p-3 font-bold text-cyan-400">{m.technique_id}</td>
                    <td className="p-3 font-sans font-bold text-white">{m.technique_name}</td>
                    <td className="p-3 font-mono text-amber-400">{m.tactic}</td>
                    <td className="p-3 font-sans text-slate-300 max-w-xs truncate">{m.finding_title}</td>
                    <td className="p-3 text-emerald-400 font-bold">{m.confidence}</td>
                    <td className="p-3 text-slate-400 uppercase text-[10px]">{m.mapping_source}</td>
                    <td className="p-3 text-right">
                      <button
                        onClick={() => viewTechniqueDetail(m.technique_id)}
                        className="px-2.5 py-1 bg-blue-950 hover:bg-blue-900 text-blue-300 border border-blue-800 rounded font-semibold text-xs inline-flex items-center space-x-1"
                      >
                        <ExternalLink className="w-3 h-3" />
                        <span>View Technique</span>
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={7} className="p-6 text-center text-slate-500 font-sans">No ATT&CK technique mappings matching filter criteria.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Technique Detail Modal (Section 13 Requirement) */}
      {selectedTechniqueId && techniqueDetail && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <div className="bg-[#111622] border border-blue-900/80 rounded-xl max-w-2xl w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <Shield className="w-5 h-5 text-blue-400" />
                <h3 className="text-base font-bold text-white">MITRE ATT&CK Technique Detail</h3>
              </div>
              <button onClick={() => { setSelectedTechniqueId(null); setTechniqueDetail(null); }} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-3 bg-amber-950/30 border border-amber-900/60 rounded-lg text-xs text-amber-300 font-mono">
              <strong>{techniqueDetail.disclaimer}</strong>
            </div>

            <div className="grid grid-cols-2 gap-4 text-xs font-mono">
              <div><span className="text-slate-400 block text-[10px]">TECHNIQUE ID:</span><strong className="text-cyan-400 text-sm">{techniqueDetail.technique_id}</strong></div>
              <div><span className="text-slate-400 block text-[10px]">TACTIC:</span><strong className="text-amber-400 text-sm">{techniqueDetail.tactic}</strong></div>
            </div>

            <div>
              <span className="text-slate-400 block text-[10px] font-mono">TECHNIQUE NAME:</span>
              <h4 className="text-sm font-bold text-white">{techniqueDetail.name}</h4>
            </div>

            <div>
              <span className="text-slate-400 block text-[10px] font-mono">DESCRIPTION:</span>
              <p className="text-xs text-slate-300 leading-relaxed mt-1">{techniqueDetail.description}</p>
            </div>

            {techniqueDetail.url && (
              <div>
                <a href={techniqueDetail.url} target="_blank" rel="noopener noreferrer" className="text-xs text-blue-400 hover:underline flex items-center space-x-1 font-mono">
                  <span>MITRE ATT&CK Reference: {techniqueDetail.url}</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
            )}

            <div className="space-y-2 pt-2 border-t border-slate-800">
              <span className="text-xs font-bold text-slate-200">Associated Findings in Project Scope</span>
              <div className="max-h-36 overflow-y-auto space-y-1">
                {techniqueDetail.mapped_findings.map((f: any) => (
                  <div key={f.id} className="p-2 bg-slate-950 rounded border border-slate-800 text-xs flex justify-between">
                    <span className="text-slate-200 font-bold">{f.title}</span>
                    <span className="font-mono text-cyan-400">{f.target_host}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => { setSelectedTechniqueId(null); setTechniqueDetail(null); }}
                className="px-4 py-2 bg-slate-800 text-slate-300 text-xs font-semibold rounded-lg hover:text-white"
              >
                Close Window
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
