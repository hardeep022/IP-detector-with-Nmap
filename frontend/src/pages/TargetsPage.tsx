import React, { useEffect, useState } from 'react';
import type { Target, Port, Scan, Finding, Evidence } from '../types';
import { api } from '../services/api';
import { SeverityBadge } from '../components/SeverityBadge';
import { TargetLabConfirmationModal } from '../components/TargetLabConfirmationModal';
import { Crosshair, Plus, ShieldCheck, ShieldAlert, Play, Lock, Search, Trash2, Server, Database, Network, Check } from 'lucide-react';

interface TargetsPageProps {
  selectedProjectId: number;
}

export const TargetsPage: React.FC<TargetsPageProps> = ({ selectedProjectId }) => {
  const [targets, setTargets] = useState<Target[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<number>(0);
  const [activeTab, setActiveTab] = useState<'overview' | 'ports' | 'scans' | 'findings' | 'evidence'>('overview');

  // Sub-resources for selected target
  const [ports, setPorts] = useState<Port[]>([]);
  const [scans, setScans] = useState<Scan[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [evidences, setEvidences] = useState<Evidence[]>([]);

  // Modal State
  const [showAddModal, setShowAddModal] = useState(false);
  const [host, setHost] = useState('');
  const [targetType, setTargetType] = useState('Server');
  const [desc, setDesc] = useState('');
  const [notes, setNotes] = useState('');
  const [isAuthorized, setIsAuthorized] = useState(true);

  // Scan Modal
  const [scanModalOpen, setScanModalOpen] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');

  const loadTargets = (targetIdToSelect?: number) => {
    api.getTargets(selectedProjectId).then((res) => {
      setTargets(res.data);
      if (targetIdToSelect) {
        setSelectedTargetId(targetIdToSelect);
      } else if (res.data.length > 0 && (selectedTargetId === 0 || !res.data.find(t => t.id === selectedTargetId))) {
        setSelectedTargetId(res.data[0].id);
      }
    });
  };

  useEffect(() => {
    loadTargets();
  }, [selectedProjectId]);

  useEffect(() => {
    if (selectedTargetId) {
      api.getTargetPorts(selectedTargetId).then(res => setPorts(res.data));
      api.getTargetScans(selectedTargetId).then(res => setScans(res.data));
      api.getFindings(selectedProjectId, selectedTargetId).then(res => setFindings(res.data));
      api.getEvidence(selectedProjectId, selectedTargetId).then(res => setEvidences(res.data));
    }
  }, [selectedTargetId, selectedProjectId]);

  const activeTarget = targets.find((t) => t.id === selectedTargetId) || targets[0];
  const lastScan = scans.length > 0 ? scans[0] : null;

  const handleCreateTarget = (e: React.FormEvent) => {
    e.preventDefault();
    if (!isAuthorized) {
      alert("Target authorization must be confirmed before adding to scope.");
      return;
    }
    api.createTarget(selectedProjectId, {
      host,
      target_type: targetType,
      description: desc,
      notes,
      authorized: isAuthorized
    }).then((res) => {
      setShowAddModal(false);
      setHost('');
      setDesc('');
      setNotes('');
      setStatusMsg(`✓ Target host ${res.data.host} added to scope.`);
      loadTargets(res.data.id);
    });
  };

  const handleConfirmedScan = () => {
    if (!activeTarget) return;
    setIsScanning(true);
    setStatusMsg(`Running authorized scan for ${activeTarget.host}...`);
    api.startProjectScan(selectedProjectId, activeTarget.id, "BASIC")
      .then(() => {
        setIsScanning(false);
        setStatusMsg(`✓ Scan completed for ${activeTarget.host}`);
        api.getTargetPorts(activeTarget.id).then(res => setPorts(res.data));
        api.getTargetScans(activeTarget.id).then(res => setScans(res.data));
      })
      .catch((err) => {
        setIsScanning(false);
        setStatusMsg(`Scan Error: ${err.response?.data?.detail || err.message}`);
      });
  };

  const getTargetIcon = (type: string) => {
    if (type.toLowerCase().includes('db') || type.toLowerCase().includes('database')) {
      return <Database className="w-4 h-4 text-emerald-400" />;
    }
    if (type.toLowerCase().includes('router') || type.toLowerCase().includes('gateway')) {
      return <Network className="w-4 h-4 text-purple-400" />;
    }
    return <Server className="w-4 h-4 text-cyan-400" />;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Crosshair className="w-5 h-5 text-cyan-400" />
            <span>Lab Targets</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Authorized lab targets for attack surface reconnaissance & vulnerability analysis.</p>
        </div>

        <button
          onClick={() => setShowAddModal(true)}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Add Target Host</span>
        </button>
      </div>

      {statusMsg && (
        <div className="p-3 bg-slate-950 border border-blue-900/80 text-blue-300 text-xs font-mono rounded-lg flex items-center justify-between shadow-lg">
          <div className="flex items-center space-x-2">
            <Check className="w-4 h-4 text-emerald-400 shrink-0" />
            <span>{statusMsg}</span>
          </div>
          <button onClick={() => setStatusMsg('')} className="text-slate-400 hover:text-white text-xs ml-3 font-sans">
            Dismiss
          </button>
        </div>
      )}

      {/* Targets Selector Bar */}
      <div className="flex items-center space-x-2 overflow-x-auto pb-2">
        {targets.map((t) => {
          const isDemo = t.host === '203.0.113.10' || (t.description || '').includes('SIMULATED') || (t.notes || '').includes('SIMULATED');
          const isTestNet = t.host.startsWith('203.0.113.');
          return (
            <button
              key={t.id}
              onClick={() => setSelectedTargetId(t.id)}
              className={`px-4 py-2 rounded-lg text-xs font-semibold flex items-center space-x-2 border transition-all shrink-0 ${
                selectedTargetId === t.id
                  ? 'bg-blue-600 border-blue-500 text-white shadow-lg shadow-blue-600/30'
                  : 'bg-[#111622] border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              {getTargetIcon(t.target_type)}
              <span className="font-mono">{isTestNet ? `Web Server (${t.host})` : t.host}</span>
              {isDemo ? (
                <span className="px-1.5 py-0.2 rounded bg-amber-950/80 text-amber-400 border border-amber-800 text-[9px] font-bold">
                  SIMULATED
                </span>
              ) : t.authorized ? (
                <span className="w-2 h-2 rounded-full bg-emerald-400" title="Authorized"></span>
              ) : (
                <span className="w-2 h-2 rounded-full bg-red-500" title="Authorization Required"></span>
              )}
            </button>
          );
        })}

        {targets.length === 0 && (
          <div className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl text-center w-full py-8 space-y-3">
            <Crosshair className="w-8 h-8 text-slate-500 mx-auto" />
            <div className="text-sm font-bold text-slate-300">No Target Hosts in Scope</div>
            <p className="text-xs text-slate-400 max-w-md mx-auto">
              Add a target host to begin reconnaissance and security analysis.
            </p>
            <div className="flex items-center justify-center pt-2">
              <button
                onClick={() => setShowAddModal(true)}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30"
              >
                <Plus className="w-4 h-4" />
                <span>Add Target Host</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {activeTarget ? (
        <div className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-6 shadow-2xl">
          {/* Target Overview Top Bar */}
          <div className="flex items-start justify-between border-b border-slate-800 pb-5">
            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h3 className="text-xl font-black text-white font-mono">
                  {activeTarget.host === '203.0.113.10' ? `Web Server (${activeTarget.host})` : activeTarget.host}
                </h3>
                <span className="px-2.5 py-0.5 rounded bg-slate-900 text-cyan-400 border border-slate-800 text-xs font-mono">
                  {activeTarget.target_type}
                </span>

                {activeTarget.host === '203.0.113.10' || (activeTarget.notes || '').includes('SIMULATED') ? (
                  <>
                    <span className="px-2.5 py-0.5 rounded-full bg-amber-950 text-amber-400 border border-amber-800 text-[10px] font-bold uppercase tracking-wider flex items-center space-x-1">
                      <ShieldCheck className="w-3.5 h-3.5" />
                      <span>SIMULATED DEMO TARGET</span>
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-purple-950 text-purple-300 border border-purple-800 text-[10px] font-bold uppercase tracking-wider">
                      AUTHORIZED DEMO
                    </span>
                    <span className="px-2.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 text-[10px] font-mono">
                      Documentation/Test IP — No Live Scan
                    </span>
                  </>
                ) : activeTarget.authorized ? (
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-bold uppercase tracking-wider flex items-center space-x-1">
                    <ShieldCheck className="w-3.5 h-3.5" />
                    <span>AUTHORIZED LAB TARGET</span>
                  </span>
                ) : (
                  <span className="px-2.5 py-0.5 rounded-full bg-red-950 text-red-400 border border-red-800 text-[10px] font-bold uppercase tracking-wider flex items-center space-x-1">
                    <ShieldAlert className="w-3.5 h-3.5" />
                    <span>AUTHORIZATION REQUIRED</span>
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400 mt-2">{activeTarget.description || 'Target host node.'}</p>
            </div>

            {/* Controls Buttons */}
            <div className="flex items-center space-x-2">
              <button
                onClick={() => {
                  const targetHost = activeTarget.host;
                  if (!window.confirm(`Are you sure you want to remove target ${targetHost}? This will delete all associated scans, ports, findings, and evidence.`)) return;
                  api.deleteTarget(activeTarget.id).then(() => {
                    setSelectedTargetId(0);
                    setStatusMsg(`✓ Target host ${targetHost} removed from scope.`);
                    loadTargets();
                  }).catch((err) => alert('Failed to remove target: ' + (err.response?.data?.detail || err.message)));
                }}
                className="px-4 py-2 bg-red-950/60 hover:bg-red-900/80 text-red-400 hover:text-red-300 font-bold text-xs rounded-lg flex items-center space-x-1.5 border border-red-800/60 transition-all"
              >
                <Trash2 className="w-4 h-4" />
                <span>Remove Target</span>
              </button>

              {activeTarget.authorized ? (
                <button
                  disabled={isScanning}
                  onClick={() => setScanModalOpen(true)}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-emerald-600/30 transition-all"
                >
                  <Play className="w-4 h-4" />
                  <span>{isScanning ? 'Scan running...' : 'START AUTHORIZED SCAN'}</span>
                </button>
              ) : (
                <button
                  disabled
                  className="px-4 py-2 bg-slate-800 text-slate-500 border border-slate-700 font-bold text-xs rounded-lg cursor-not-allowed"
                >
                  SCANNING DISABLED
                </button>
              )}
            </div>
          </div>

          {/* Authorization Enforcement Banner */}
          {!activeTarget.authorized && (
            <div className="bg-red-950/40 border border-red-900/80 p-4 rounded-xl flex items-center space-x-3 text-red-300 text-xs">
              <Lock className="w-5 h-5 text-red-400 shrink-0" />
              <div>
                <strong className="block font-bold">Scanning Disabled (Safety Safeguard)</strong>
                <span>Scanning is disabled until this target is explicitly confirmed as an authorized lab target.</span>
              </div>
            </div>
          )}

          {/* Reconnaissance Summary Card */}
          <div className="bg-slate-900/80 border border-slate-800 p-5 rounded-xl space-y-3">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2">
              <div className="flex items-center space-x-2">
                <Search className="w-4 h-4 text-cyan-400" />
                <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Reconnaissance Summary</h4>
              </div>
              <span className="text-[10px] font-mono text-slate-400">
                Last Scan: {lastScan ? new Date(lastScan.started_at).toLocaleString() : 'No scans executed'}
              </span>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-center">
              <div className="p-2.5 bg-slate-950 rounded-lg border border-slate-800/80">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Total Discovered Ports</div>
                <div className="text-lg font-bold text-white font-mono mt-0.5">{ports.length}</div>
              </div>

              <div className="p-2.5 bg-slate-950 rounded-lg border border-slate-800/80">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Open Ports</div>
                <div className="text-lg font-bold text-emerald-400 font-mono mt-0.5">{ports.filter(p => p.state === 'open').length}</div>
              </div>

              <div className="p-2.5 bg-slate-950 rounded-lg border border-slate-800/80">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Services Identified</div>
                <div className="text-lg font-bold text-cyan-400 font-mono mt-0.5">{ports.filter(p => p.service !== 'unknown').length}</div>
              </div>

              <div className="p-2.5 bg-slate-950 rounded-lg border border-slate-800/80">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Findings</div>
                <div className="text-lg font-bold text-amber-400 font-mono mt-0.5">{findings.length}</div>
              </div>

              <div className="p-2.5 bg-slate-950 rounded-lg border border-slate-800/80">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Scan Status</div>
                <div className="text-xs font-bold text-emerald-400 font-mono mt-1">
                  {lastScan ? lastScan.status : 'Ready'}
                </div>
              </div>
            </div>
          </div>

          {/* Target Details Tabs */}
          <div className="border-b border-slate-800 flex space-x-4">
            {(['overview', 'ports', 'scans', 'findings'] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`pb-3 text-xs font-bold uppercase tracking-wider border-b-2 transition-all ${
                  activeTab === tab
                    ? 'border-blue-500 text-blue-400'
                    : 'border-transparent text-slate-400 hover:text-slate-200'
                }`}
              >
                {tab} ({tab === 'ports' ? ports.length : tab === 'scans' ? scans.length : findings.length})
              </button>
            ))}
          </div>

          {/* Tab Content */}
          <div className="pt-2">
            {activeTab === 'overview' && (
              <div className="space-y-4 text-xs">
                <div className="bg-slate-900/60 border border-slate-800 p-4 rounded-lg space-y-2">
                  <div className="font-bold text-slate-300">Target Host Notes</div>
                  <p className="text-slate-400">{activeTarget.notes || 'No custom analyst notes added.'}</p>
                </div>
              </div>
            )}

            {activeTab === 'ports' && (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs font-mono">
                  <thead className="bg-slate-900 text-slate-400 uppercase border-b border-slate-800">
                    <tr>
                      <th className="p-3">Port</th>
                      <th className="p-3">Protocol</th>
                      <th className="p-3">Service</th>
                      <th className="p-3">Product / Version</th>
                      <th className="p-3">State</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 text-slate-300">
                    {ports.map((p) => (
                      <tr key={p.id}>
                        <td className="p-3 font-bold text-blue-400">:{p.port}</td>
                        <td className="p-3">{p.protocol}</td>
                        <td className="p-3 text-cyan-400">{p.service}</td>
                        <td className="p-3">{p.product} {p.version}</td>
                        <td className="p-3 text-emerald-400 font-bold">{p.state}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {activeTab === 'scans' && (
              <div className="space-y-3">
                {scans.map((s) => (
                  <div key={s.id} className="bg-slate-900/60 border border-slate-800 p-4 rounded-lg flex items-center justify-between text-xs font-mono">
                    <div>
                      <div className="font-bold text-blue-400">{s.scan_type}</div>
                      <div className="text-[11px] text-slate-400">{new Date(s.started_at).toLocaleString()}</div>
                    </div>
                    <span className="px-2.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px]">
                      {s.status}
                    </span>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'findings' && (
              <div className="space-y-3">
                {findings.map((f) => (
                  <div key={f.id} className="bg-slate-900/60 border border-slate-800 p-4 rounded-lg flex items-center justify-between text-xs">
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        <SeverityBadge severity={f.severity} size="sm" />
                        <span className="font-bold text-white">{f.title}</span>
                      </div>
                      <p className="text-slate-400 text-[11px]">{f.description}</p>
                    </div>
                    <div className="font-mono text-sm font-bold text-amber-400">{f.risk_score}/100 Risk</div>
                  </div>
                ))}
              </div>
            )}

            {/* Evidence tab hidden for simplified presentation */}
            {false && activeTab === 'evidence' && (
              <div className="space-y-3">
                {evidences.map((e) => (
                  <div key={e.id} className="bg-slate-900/60 border border-slate-800 p-4 rounded-lg space-y-2 text-xs">
                    <div className="font-bold text-slate-200">{e.filename || 'Evidence File'}</div>
                    <pre className="p-3 bg-slate-950 border border-slate-800 rounded font-mono text-slate-300 text-[11px]">{e.content}</pre>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ) : null}

      {/* Add Custom Target Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <form onSubmit={handleCreateTarget} className="bg-[#111622] border border-slate-800 rounded-xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2">
              <h3 className="text-lg font-bold text-white">Add Target Host</h3>
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-white text-xs"
              >
                ✕
              </button>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Hostname or IP Address</label>
              <input
                required
                value={host}
                onChange={(e) => setHost(e.target.value)}
                placeholder="e.g. 192.168.56.10"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none font-mono"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Target Type</label>
              <select
                value={targetType}
                onChange={(e) => setTargetType(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
              >
                <option value="Server">Server</option>
                <option value="Workstation">Workstation</option>
                <option value="Router">Router / Gateway</option>
                <option value="Database">Database Host</option>
              </select>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Target Description</label>
              <input
                value={desc}
                onChange={(e) => setDesc(e.target.value)}
                placeholder="e.g. Metasploitable3 Linux Sandbox"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <label className="flex items-start space-x-2.5 p-3.5 bg-slate-900 border border-slate-800 rounded-lg cursor-pointer">
              <input
                type="checkbox"
                checked={isAuthorized}
                onChange={(e) => setIsAuthorized(e.target.checked)}
                className="w-4 h-4 text-blue-600 rounded bg-slate-950 border-slate-700 mt-0.5"
              />
              <span className="text-xs font-semibold text-slate-200">
                I confirm that this target belongs to an authorized security testing environment.
              </span>
            </label>

            <div className="flex justify-end space-x-3 pt-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="px-4 py-2 bg-slate-800 text-slate-400 text-xs font-semibold rounded-lg hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg"
              >
                Add Target Host
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Target Safeguard Modal */}
      <TargetLabConfirmationModal
        isOpen={scanModalOpen}
        onClose={() => setScanModalOpen(false)}
        onConfirm={handleConfirmedScan}
        targetIp={activeTarget?.host || '127.0.0.1'}
        actionTitle="Execute Authorized Recon Scan"
      />
    </div>
  );
};


