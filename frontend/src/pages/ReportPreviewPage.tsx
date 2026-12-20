import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  FileText,
  ArrowLeft,
  Download,
  RefreshCw,
  ExternalLink
} from 'lucide-react';
import { api } from '../services/api';
import type { Report } from '../types';

export const ReportPreviewPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const reportId = Number(id);

  const [report, setReport] = useState<Report | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [iframeKey, setIframeKey] = useState<number>(0);

  useEffect(() => {
    if (reportId) {
      loadReportDetail();
    }
  }, [reportId]);

  const loadReportDetail = async () => {
    try {
      setLoading(true);
      const res = await api.getReport(reportId);
      setReport(res.data);
    } catch (err: any) {
      setError('Report not found or unavailable.');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = () => {
    setIframeKey((prev) => prev + 1);
  };

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400 text-xs">
        Loading Report Preview #{reportId}...
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="p-8 text-center space-y-4">
        <p className="text-sm text-rose-400 font-semibold">{error || 'Report not found.'}</p>
        <button
          onClick={() => navigate('/reports')}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-lg text-xs font-semibold"
        >
          Return to Report Center
        </button>
      </div>
    );
  }

  const htmlUrl = api.getReportHtmlUrl(reportId);
  const pdfUrl = api.getReportPdfUrl(reportId);

  return (
    <div className="flex flex-col h-[calc(100vh-2rem)] p-4 space-y-4 max-w-[1400px] mx-auto">
      {/* Top Toolbar */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl px-5 py-3.5 flex flex-col md:flex-row items-center justify-between gap-4 shrink-0 shadow-lg">
        <div className="flex items-center space-x-3 w-full md:w-auto">
          <button
            onClick={() => navigate('/reports')}
            className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition"
            title="Back to Reports"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="p-2 bg-blue-600/20 border border-blue-500/40 rounded-lg text-blue-400">
            <FileText className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white tracking-tight flex items-center gap-2">
              <span>{report.name}</span>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-950/60 border border-emerald-700/60 text-emerald-300 font-mono">
                {report.status}
              </span>
            </h1>
            <p className="text-[11px] text-slate-400">
              Findings: <strong>{report.finding_count}</strong> &bull; Overall Risk: <strong>{report.overall_risk}/100</strong>
            </p>
          </div>
        </div>

        {/* Toolbar Buttons */}
        <div className="flex items-center space-x-2.5 w-full md:w-auto justify-end">
          <button
            onClick={handleRefresh}
            className="flex items-center space-x-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold border border-slate-700 transition"
            title="Refresh Preview"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>

          <a
            href={htmlUrl}
            target="_blank"
            rel="noreferrer"
            className="flex items-center space-x-1.5 px-3 py-1.5 bg-blue-600/20 hover:bg-blue-600 text-blue-300 hover:text-white border border-blue-500/40 rounded-lg text-xs font-semibold transition"
          >
            <ExternalLink className="w-3.5 h-3.5" />
            <span>Download HTML</span>
          </a>

          <a
            href={pdfUrl}
            target="_blank"
            rel="noreferrer"
            className="flex items-center space-x-1.5 px-3.5 py-1.5 bg-rose-950/60 hover:bg-rose-900 text-rose-200 border border-rose-800/60 rounded-lg text-xs font-semibold shadow-md shadow-rose-900/20 transition"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download PDF</span>
          </a>
        </div>
      </div>

      {/* Embedded Iframe Container */}
      <div className="flex-1 bg-slate-950 border border-slate-800 rounded-xl overflow-hidden shadow-2xl relative">
        <iframe
          key={iframeKey}
          src={htmlUrl}
          title={`Report Preview #${reportId}`}
          className="w-full h-full border-0 bg-[#0f172a]"
        />
      </div>
    </div>
  );
};
