import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText,
  Plus,
  Eye,
  Trash2,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Folder,
  Shield
} from 'lucide-react';
import { api } from '../services/api';
import type { Project, Report } from '../types';

export const ReportsPage: React.FC = () => {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [_error, setError] = useState<string | null>(null);

  // Modal State
  const [showModal, setShowModal] = useState<boolean>(false);
  const [reportName, setReportName] = useState<string>('');
  const [reportFormat, setReportFormat] = useState<string>('BOTH');
  const [generating, setGenerating] = useState<boolean>(false);

  // Demo Reset Modal State
  const [showResetModal, setShowResetModal] = useState<boolean>(false);
  const [resetting, setResetting] = useState<boolean>(false);

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (selectedProjectId) {
      loadReports(selectedProjectId);
    }
  }, [selectedProjectId]);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const res = await api.getProjects();
      setProjects(res.data);
      if (res.data.length > 0) {
        setSelectedProjectId(res.data[0].id);
      }
    } catch (err: any) {
      setError('Failed to load projects.');
    } finally {
      setLoading(false);
    }
  };

  const loadReports = async (projId: number) => {
    try {
      const res = await api.getProjectReports(projId);
      setReports(res.data);
    } catch (err: any) {
      console.error('Failed to load reports:', err);
    }
  };

  const handleGenerateReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProjectId || !reportName.trim()) return;

    try {
      setGenerating(true);
      const res = await api.createReport(selectedProjectId, reportName, reportFormat);
      setShowModal(false);
      setReportName('');
      await loadReports(selectedProjectId);
      navigate(`/reports/${res.data.id}`);
    } catch (err: any) {
      alert('Error generating report: ' + (err.response?.data?.detail || err.message));
    } finally {
      setGenerating(false);
    }
  };

  const handleDeleteReport = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this report?')) return;
    try {
      await api.deleteReport(id);
      if (selectedProjectId) loadReports(selectedProjectId);
    } catch (err: any) {
      alert('Failed to delete report.');
    }
  };

  const handleResetDemo = async () => {
    try {
      setResetting(true);
      await api.resetDemoData();
      setShowResetModal(false);
      await loadProjects();
      alert('Demo data has been reset to baseline state.');
    } catch (err: any) {
      alert('Failed to reset demo data.');
    } finally {
      setResetting(false);
    }
  };

  const currentProject = projects.find((p) => p.id === selectedProjectId);

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      {/* Header Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <div className="p-2.5 bg-blue-600/20 border border-blue-500/40 rounded-xl text-blue-400">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
                <span>Executive Report Center</span>
              </h1>
              <p className="text-xs text-slate-400">
                Generate, preview, and export security assessment reports.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setShowModal(true)}
            disabled={!selectedProjectId}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-lg shadow-blue-600/20 transition disabled:opacity-50"
          >
            <Plus className="w-4 h-4" />
            <span>Generate New Report</span>
          </button>
        </div>
      </div>

      {/* Project Selector Bar */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-3 w-full sm:w-auto">
          <Folder className="w-5 h-5 text-blue-400" />
          <span className="text-xs font-semibold text-slate-300">Active Scope Project:</span>
          <select
            value={selectedProjectId || ''}
            onChange={(e) => setSelectedProjectId(Number(e.target.value))}
            className="bg-slate-800 border border-slate-700 text-white text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-blue-500 font-medium"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} {p.authorized_lab ? '(Authorized Lab)' : ''}
              </option>
            ))}
          </select>
        </div>

        {currentProject && (
          <div className="flex items-center space-x-2 text-xs text-slate-400">
            <Shield className="w-4 h-4 text-emerald-400" />
            <span>Status: <strong className="text-white">{currentProject.status}</strong></span>
          </div>
        )}
      </div>

      {/* Reports Table */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white flex items-center gap-2">
            <span>Generated Reports Catalog</span>
            <span className="text-xs text-slate-500 font-normal">({reports.length} total)</span>
          </h2>
          <button
            onClick={() => selectedProjectId && loadReports(selectedProjectId)}
            className="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition"
            title="Refresh list"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>

        {loading ? (
          <div className="p-12 text-center text-slate-400 text-xs">Loading reports...</div>
        ) : reports.length === 0 ? (
          <div className="p-12 text-center text-slate-400 text-xs space-y-3">
            <FileText className="w-8 h-8 text-slate-600 mx-auto" />
            <p>No reports generated yet for this project.</p>
            <button
              onClick={() => setShowModal(true)}
              className="px-4 py-2 bg-blue-600/30 hover:bg-blue-600/50 text-blue-300 rounded-lg text-xs font-semibold transition"
            >
              Generate Initial Executive Report
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/60 text-slate-400 uppercase font-mono text-[11px] border-b border-slate-800">
                <tr>
                  <th className="px-6 py-3.5">Report Title</th>
                  <th className="px-6 py-3.5">Project Scope</th>
                  <th className="px-6 py-3.5">Format</th>
                  <th className="px-6 py-3.5">Created Date</th>
                  <th className="px-6 py-3.5">Status</th>
                  <th className="px-6 py-3.5">Findings</th>
                  <th className="px-6 py-3.5">Overall Risk</th>
                  <th className="px-6 py-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {reports.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-800/40 transition">
                    <td className="px-6 py-4 font-semibold text-white flex items-center space-x-2">
                      <FileText className="w-4 h-4 text-blue-400 shrink-0" />
                      <span>{r.name}</span>
                    </td>
                    <td className="px-6 py-4 text-slate-400">{r.project_name || currentProject?.name}</td>
                    <td className="px-6 py-4 font-mono text-[11px]">
                      <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300">
                        {r.format}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-slate-400">
                      {new Date(r.created_at).toLocaleString()}
                    </td>
                    <td className="px-6 py-4">
                      <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full bg-emerald-950/50 border border-emerald-700/60 text-emerald-300 text-[11px] font-medium">
                        <CheckCircle2 className="w-3 h-3" />
                        <span>{r.status}</span>
                      </span>
                    </td>
                    <td className="px-6 py-4 font-medium text-white">{r.finding_count}</td>
                    <td className="px-6 py-4">
                      <span className="font-bold text-amber-400">{r.overall_risk} / 100</span>
                    </td>
                    <td className="px-6 py-4 text-right space-x-2">
                      <button
                        onClick={() => navigate(`/reports/${r.id}`)}
                        className="px-3 py-1.5 bg-blue-600/20 hover:bg-blue-600 text-blue-300 hover:text-white rounded-md font-semibold transition"
                        title="View Report Preview"
                      >
                        <Eye className="w-3.5 h-3.5 inline mr-1" />
                        View
                      </button>
                      <a
                        href={api.getReportHtmlUrl(r.id)}
                        target="_blank"
                        rel="noreferrer"
                        className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-md transition"
                        title="Download HTML Report"
                      >
                        HTML
                      </a>
                      <a
                        href={api.getReportPdfUrl(r.id)}
                        target="_blank"
                        rel="noreferrer"
                        className="px-2.5 py-1.5 bg-rose-950/40 hover:bg-rose-900/60 text-rose-300 border border-rose-800/60 rounded-md transition"
                        title="Download PDF Report"
                      >
                        PDF
                      </a>
                      <button
                        onClick={() => handleDeleteReport(r.id)}
                        className="p-1.5 text-slate-500 hover:text-rose-400 transition"
                        title="Delete Report"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Generate Report Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-md w-full shadow-2xl space-y-5">
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              <FileText className="w-5 h-5 text-blue-400" />
              <span>Generate Executive Security Report</span>
            </h3>

            <form onSubmit={handleGenerateReport} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">
                  Report Title
                </label>
                <input
                  type="text"
                  required
                  value={reportName}
                  onChange={(e) => setReportName(e.target.value)}
                  placeholder="e.g. Executive Penetration Assessment Report"
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-xs focus:outline-none focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">
                  Report Format
                </label>
                <select
                  value={reportFormat}
                  onChange={(e) => setReportFormat(e.target.value)}
                  className="w-full bg-slate-800 border border-slate-700 text-white rounded-lg px-3 py-2 text-xs focus:outline-none focus:border-blue-500"
                >
                  <option value="BOTH">HTML + PDF Document Package</option>
                  <option value="HTML">HTML Standalone Report Only</option>
                  <option value="PDF">PDF Printable Document Only</option>
                </select>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-[11px] text-slate-400 space-y-1">
                <p className="font-semibold text-slate-300">Guarantees &amp; Security Filter:</p>
                <ul className="list-disc list-inside space-y-0.5">
                  <li>Filters sensitive credentials &amp; API keys automatically.</li>
                  <li>Includes 16 standard executive assessment sections.</li>
                </ul>
              </div>

              <div className="flex justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs rounded-lg font-semibold transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={generating}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs rounded-lg font-semibold shadow-lg shadow-blue-600/20 transition disabled:opacity-50"
                >
                  {generating ? 'Generating Report...' : 'Generate Report'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Demo Reset Confirmation Modal */}
      {showResetModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-md w-full shadow-2xl space-y-4">
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              <AlertCircle className="w-5 h-5 text-amber-400" />
              <span>Confirm Demo Dataset Reset</span>
            </h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              This action will reset the simulated <strong>"College Cybersecurity Lab"</strong> project to its original baseline demonstration state (targets, scans, findings, MITRE mappings, and AI analysis).
            </p>
            <p className="text-xs text-emerald-400 font-medium">
              Note: Non-demo user-created projects will remain completely untouched.
            </p>
            <div className="flex justify-end space-x-3 pt-3">
              <button
                type="button"
                onClick={() => setShowResetModal(false)}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs rounded-lg font-semibold transition"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleResetDemo}
                disabled={resetting}
                className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs rounded-lg font-semibold transition disabled:opacity-50"
              >
                {resetting ? 'Resetting Data...' : 'Reset Demo Data'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
