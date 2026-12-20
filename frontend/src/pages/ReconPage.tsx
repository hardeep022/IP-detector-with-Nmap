import React, { useEffect, useState } from 'react';
import type { Target, Scan, Port, Project } from '../types';
import { api } from '../services/api';
import { TargetLabConfirmationModal } from '../components/TargetLabConfirmationModal';
import { Search, Upload, Play, ShieldCheck, ShieldAlert, Terminal, X, Eye, Cpu } from 'lucide-react';

interface ReconPageProps {
  selectedProjectId: number;
}

export const ReconPage: React.FC<ReconPageProps> = ({ selectedProjectId }) => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [projectId, setProjectId] = useState<number>(selectedProjectId);
  const [targets, setTargets] = useState<Target[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<number>(0);
  const [scanProfile, setScanProfile] = useState<'QUICK' | 'FULL_TCP' | 'FULL_TCP_SERVICE' | 'BASIC' | 'SERVICE' | 'IMPORTED_XML' | 'ADVANCED_UDP'>('QUICK');
  
  const [scans, setScans] = useState<Scan[]>([]);
  const [selectedScanId, setSelectedScanId] = useState<number | null>(null);
  const [scanPorts, setScanPorts] = useState<Port[]>([]);
  const [scanDetail, setScanDetail] = useState<Scan | null>(null);

  // XML Import Modal State
  const [showImportModal, setShowImportModal] = useState(false);
  const [xmlContent, setXmlContent] = useState('');

  // Safeguard Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [isScanning, setIsScanning] = useState(false);
  const [analyzingScanId, setAnalyzingScanId] = useState<number | null>(null);

  useEffect(() => {
    setProjectId(selectedProjectId);
  }, [selectedProjectId]);

  useEffect(() => {
    api.getProjects().then(res => setProjects(res.data));
  }, []);

  const loadTargetsAndScans = (selectTargetId?: number) => {
    if (projectId) {
      api.getProjectTargets(projectId).then((res) => {
        setTargets(res.data);
        if (selectTargetId) {
          setSelectedTargetId(selectTargetId);
        } else if (res.data.length > 0 && (!selectedTargetId || !res.data.find(t => t.id === selectedTargetId))) {
          setSelectedTargetId(res.data[0].id);
        }
      });
      api.getProjectScans(projectId).then(res => setScans(res.data));
    }
  };

  useEffect(() => {
    loadTargetsAndScans();
  }, [projectId]);

  const activeTarget = targets.find((t) => t.id === selectedTargetId) || targets[0];



  const handleStartScanClick = () => {
    if (!activeTarget) return;
    if (!activeTarget.authorized) {
      alert("Scanning is disabled because this target is not explicitly confirmed as an authorized lab target.");
      return;
    }
    setModalOpen(true);
  };

  const handleConfirmedLiveScan = () => {
    if (!activeTarget || !projectId) return;
    setIsScanning(true);
    setStatusMsg(`Scan running: Executing ${scanProfile} scan against authorized lab host ${activeTarget.host}...`);

    api.startProjectScan(projectId, activeTarget.id, scanProfile)
      .then((res) => {
        setStatusMsg(`✓ Scan completed for ${activeTarget.host} (${scanProfile})`);
        setIsScanning(false);
        api.getProjectScans(projectId).then(r => setScans(r.data));
        viewScanResults(res.data.id);
      })
      .catch((err) => {
        setIsScanning(false);
        setStatusMsg(`Scan Error: ${err.response?.data?.detail || err.message}`);
      });
  };

  const handleImportXmlSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!xmlContent.trim()) {
      alert("Please supply valid Nmap XML content.");
      return;
    }
    if (!activeTarget) return;

    setStatusMsg("Ingesting Nmap XML results...");
    api.importNmapXml(activeTarget.id, xmlContent, true)
      .then((res) => {
        setShowImportModal(false);
        setXmlContent('');
        setStatusMsg("✓ Nmap XML file ingested and parsed successfully.");
        api.getProjectScans(projectId).then(r => setScans(r.data));
        viewScanResults(res.data.id);
      })
      .catch((err) => {
        setStatusMsg(`XML Import Error: ${err.response?.data?.detail || err.message}`);
      });
  };

  const viewScanResults = (scanId: number) => {
    setSelectedScanId(scanId);
    api.getScan(scanId).then(r => setScanDetail(r.data));
    api.getScanPorts(scanId).then(r => setScanPorts(r.data));
  };

  const analyzeScanForFindings = (scanId: number) => {
    setAnalyzingScanId(scanId);
    api.analyzeScan(scanId)
      .then((res) => {
        setStatusMsg(`✓ ${res.data.message}`);
      })
      .catch((err) => {
        setStatusMsg(`Rule Analysis Error: ${err.response?.data?.detail || err.message}`);
      })
      .finally(() => setAnalyzingScanId(null));
  };

  const loadSampleXml = () => {
    const sample = `<?xml version="1.0" encoding="UTF-8"?>
<nmaprun version="7.92">
  <host>
    <status state="up"/>
    <address addr="${activeTarget?.host || '192.168.56.10'}" addrtype="ipv4"/>
    <hostnames><hostname name="win-lab-server.local"/></hostnames>
    <ports>
      <port protocol="tcp" portid="21"><state state="open"/><service name="ftp" product="vsftpd" version="2.3.4"/></port>
      <port protocol="tcp" portid="80"><state state="open"/><service name="http" product="Apache httpd" version="2.2.8"/></port>
      <port protocol="tcp" portid="445"><state state="open"/><service name="microsoft-ds" product="Windows SMB" version="v1/v2"/></port>
      <port protocol="tcp" portid="3389"><state state="open"/><service name="ms-wbt-server" product="Microsoft RDP" version="TLS 1.2"/></port>
    </ports>
  </host>
</nmaprun>`;
    setXmlContent(sample);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Search className="w-5 h-5 text-blue-400" />
            <span>Reconnaissance</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Run authorized scans or import scan results for lab targets.</p>
        </div>

        <button
          onClick={() => setShowImportModal(true)}
          className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-cyan-600/20 transition-all"
        >
          <Upload className="w-4 h-4" />
          <span>Import Nmap XML</span>
        </button>
      </div>

      {/* Control Panel Card */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-6 shadow-xl">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          
          {/* 1. Project Selector */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Select Project</label>
            <select
              value={projectId}
              onChange={(e) => setProjectId(Number(e.target.value))}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-blue-400 font-bold focus:outline-none"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>

          {/* 2. Target Selector */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Select Target Host</label>
            <select
              value={selectedTargetId}
              onChange={(e) => setSelectedTargetId(Number(e.target.value))}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs font-mono text-cyan-400 font-bold focus:outline-none"
            >
              {targets.map((t) => (
                <option key={t.id} value={t.id}>{t.host} ({t.target_type})</option>
              ))}
            </select>
          </div>

          {/* 3. Scan Profile Selector */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Recon Profile</label>
            <select
              value={scanProfile}
              onChange={(e) => setScanProfile(e.target.value as any)}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white font-bold focus:outline-none"
            >
              <option value="QUICK">Quick (Fast Demonstration Scan)</option>
              <option value="FULL_TCP">Full TCP (Ports 1–65535)</option>
              <option value="FULL_TCP_SERVICE">Full TCP + Service Detection (Two-Stage)</option>
              <option value="ADVANCED_UDP" disabled>Advanced UDP (Lab feature — Disabled)</option>
              <option value="IMPORTED_XML">Imported Nmap XML File</option>
            </select>
          </div>

        </div>

        {/* Profile Info / Warning Banners */}
        {(scanProfile === 'FULL_TCP' || scanProfile === 'FULL_TCP_SERVICE') && (
          <div className="p-3 bg-amber-950/40 border border-amber-800/60 rounded-lg text-xs text-amber-300 space-y-1">
            <div className="font-semibold flex items-center space-x-1.5">
              <span>⚠️</span>
              <span>Full TCP scans may take longer than Quick scans.</span>
            </div>
            {scanProfile === 'FULL_TCP_SERVICE' && (
              <div className="text-[11px] text-amber-200/90 pl-5 font-mono space-y-0.5">
                <div>• Stage 1: Full TCP discovery (Ports 1–65535)</div>
                <div>• Stage 2: Service/version detection on discovered open ports</div>
              </div>
            )}
          </div>
        )}

        {/* Authorization Banner & Action Row */}
        <div className="flex flex-col md:flex-row items-center justify-between gap-4 pt-4 border-t border-slate-800/80">
          <div className="flex items-center space-x-3">
            {activeTarget?.authorized ? (
              <span className="px-3 py-1 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 text-xs font-bold uppercase tracking-wider flex items-center space-x-1.5">
                <ShieldCheck className="w-4 h-4" />
                <span>AUTHORIZED LAB TARGET</span>
              </span>
            ) : (
              <span className="px-3 py-1 rounded-full bg-red-950 text-red-400 border border-red-800 text-xs font-bold uppercase tracking-wider flex items-center space-x-1.5">
                <ShieldAlert className="w-4 h-4" />
                <span>AUTHORIZATION REQUIRED</span>
              </span>
            )}
            <span className="text-xs text-slate-400 font-mono">Host: {activeTarget?.host || 'N/A'}</span>
          </div>

          <div>
            {activeTarget?.authorized ? (
              <button
                disabled={isScanning}
                onClick={handleStartScanClick}
                className="px-6 py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-2 shadow-lg shadow-blue-600/30 transition-all"
              >
                <Play className="w-4 h-4" />
                <span>{isScanning ? 'Scan running...' : 'Start Authorized Scan'}</span>
              </button>
            ) : (
              <button
                disabled
                className="px-6 py-2.5 bg-slate-800 text-slate-500 border border-slate-700 font-bold text-xs rounded-lg cursor-not-allowed"
              >
                Scanning Disabled
              </button>
            )}
          </div>
        </div>

        {!activeTarget?.authorized && (
          <div className="p-3 bg-red-950/30 border border-red-900/60 rounded-lg text-xs text-red-300">
            Scanning is disabled because this target is not explicitly confirmed as an authorized lab target.
          </div>
        )}

        {statusMsg && (
          <div className="p-3 bg-slate-950 border border-blue-900 text-blue-300 text-xs font-mono rounded-lg flex items-center space-x-2">
            <Terminal className="w-4 h-4 text-blue-400" />
            <span>{statusMsg}</span>
          </div>
        )}
      </div>

      {/* Scan Results Panel */}
      {selectedScanId && scanDetail && (
        <div className="bg-[#111622] border border-blue-900/60 rounded-xl p-6 space-y-5 shadow-2xl">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center space-x-3">
              <span className="px-2.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-xs font-mono font-bold">
                {scanDetail.status}
              </span>
              <h3 className="text-base font-bold text-white">SCAN SUMMARY — Scan #{scanDetail.id}</h3>
            </div>

            {/* Analyze Button (Stage 17 Requirement) */}
            <div className="flex items-center space-x-3">
              <button
                onClick={() => analyzeScanForFindings(scanDetail.id)}
                disabled={analyzingScanId === scanDetail.id}
                className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-amber-600/20 transition-all"
              >
                <Cpu className="w-4 h-4" />
                <span>{analyzingScanId === scanDetail.id ? 'Evaluating Rules...' : 'ANALYZE FOR FINDINGS'}</span>
              </button>
              <button onClick={() => setSelectedScanId(null)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-5 gap-3 bg-slate-900/60 border border-slate-800 p-3 rounded-lg text-xs font-mono">
            <div><span className="text-slate-400 block text-[10px]">TARGET:</span><strong>{scanDetail.target_host}</strong></div>
            <div><span className="text-slate-400 block text-[10px]">SCAN PROFILE:</span><strong className="text-blue-400">{scanDetail.scan_type}</strong></div>
            <div><span className="text-slate-400 block text-[10px]">STARTED:</span><span>{new Date(scanDetail.started_at).toLocaleTimeString()}</span></div>
            <div><span className="text-slate-400 block text-[10px]">COMPLETED:</span><span>{scanDetail.completed_at ? new Date(scanDetail.completed_at).toLocaleTimeString() : 'In Progress'}</span></div>
            <div><span className="text-slate-400 block text-[10px]">DURATION:</span><strong className="text-cyan-400">{scanDetail.duration_seconds || 8} seconds</strong></div>
          </div>

          {/* Discovered Services Table */}
          <div className="space-y-2">
            <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Discovered Services</h4>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs font-mono">
                <thead className="bg-slate-900 text-slate-400 uppercase border-b border-slate-800">
                  <tr>
                    <th className="p-3">Port</th>
                    <th className="p-3">Protocol</th>
                    <th className="p-3">State</th>
                    <th className="p-3">Service</th>
                    <th className="p-3">Product</th>
                    <th className="p-3">Version</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-slate-200">
                  {scanPorts.length > 0 ? (
                    scanPorts.map((p) => (
                      <tr key={p.id}>
                        <td className="p-3 font-bold text-blue-400">:{p.port}</td>
                        <td className="p-3">{p.protocol}</td>
                        <td className="p-3 text-emerald-400 font-bold">{p.state}</td>
                        <td className="p-3 text-cyan-400">{p.service}</td>
                        <td className="p-3 text-slate-300">{p.product || 'N/A'}</td>
                        <td className="p-3 text-slate-400">{p.version || 'N/A'}</td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={6} className="p-4 text-center text-slate-500 font-sans">No open ports enumerated in this scan.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Scan History Table */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl">
        <h3 className="text-sm font-bold text-white">Project Reconnaissance Scan History</h3>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/80 text-slate-400 uppercase font-semibold border-b border-slate-800">
              <tr>
                <th className="p-3">Date</th>
                <th className="p-3">Target Host</th>
                <th className="p-3">Scan Profile</th>
                <th className="p-3">Status</th>
                <th className="p-3">Open Ports</th>
                <th className="p-3">Duration</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
              {scans.map((s) => (
                <tr key={s.id} className="hover:bg-slate-900/40">
                  <td className="p-3 text-slate-400">{new Date(s.started_at).toLocaleString()}</td>
                  <td className="p-3 font-bold text-blue-400">{s.target_host}</td>
                  <td className="p-3 font-sans font-bold text-slate-200">{s.scan_type}</td>
                  <td className="p-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      s.status === 'Completed' ? 'bg-emerald-950 text-emerald-400 border border-emerald-800' : 'bg-red-950 text-red-400 border border-red-800'
                    }`}>
                      {s.status}
                    </span>
                  </td>
                  <td className="p-3 font-bold text-cyan-400">{s.open_ports ?? 4}</td>
                  <td className="p-3 text-slate-400">{s.duration_seconds || 8}s</td>
                  <td className="p-3 text-right space-x-2">
                    <button
                      onClick={() => analyzeScanForFindings(s.id)}
                      className="px-2.5 py-1 bg-amber-950 hover:bg-amber-900 text-amber-300 border border-amber-800 rounded font-semibold text-xs inline-flex items-center space-x-1"
                    >
                      <Cpu className="w-3.5 h-3.5" />
                      <span>Analyze</span>
                    </button>
                    <button
                      onClick={() => viewScanResults(s.id)}
                      className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded font-semibold text-xs inline-flex items-center space-x-1"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span>View Results</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* XML Import Modal */}
      {showImportModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <form onSubmit={handleImportXmlSubmit} className="bg-[#111622] border border-slate-800 rounded-xl max-w-lg w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <Upload className="w-5 h-5 text-cyan-400" />
                <h3 className="text-base font-bold text-white">Import Nmap XML Result</h3>
              </div>
              <button type="button" onClick={() => loadSampleXml()} className="text-[11px] font-bold text-blue-400 bg-blue-950 px-2 py-1 rounded border border-blue-800">
                Load Sample XML
              </button>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Target Host</label>
              <input
                disabled
                value={activeTarget?.host || ''}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs font-mono text-cyan-400 font-bold"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Nmap XML Content (&lt; 10MB)</label>
              <textarea
                required
                value={xmlContent}
                onChange={(e) => setXmlContent(e.target.value)}
                placeholder="<nmaprun>...</nmaprun>"
                className="w-full h-44 bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs font-mono text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div className="flex justify-end space-x-3 pt-2">
              <button
                type="button"
                onClick={() => setShowImportModal(false)}
                className="px-4 py-2 bg-slate-800 text-slate-400 text-xs font-semibold rounded-lg hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold rounded-lg"
              >
                Ingest & Parse XML
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Target Safeguard Modal */}
      <TargetLabConfirmationModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onConfirm={handleConfirmedLiveScan}
        targetIp={activeTarget?.host || '127.0.0.1'}
        actionTitle={`Launch ${scanProfile} Scan`}
      />
    </div>
  );
};
