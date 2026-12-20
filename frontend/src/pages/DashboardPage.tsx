import React, { useEffect, useState } from 'react';
import type { ProjectDashboardData } from '../types';
import { api } from '../services/api';
import { ShieldAlert, Crosshair, Search, Activity, CheckCircle, ArrowRight, AlertTriangle, Bot, FileText } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie } from 'recharts';
import { useNavigate } from 'react-router-dom';

interface DashboardPageProps {
  selectedProjectId: number;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({ selectedProjectId }) => {
  const [data, setData] = useState<ProjectDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const fetchDashboard = () => {
    setLoading(true);
    setError(null);
    const pid = selectedProjectId > 0 ? selectedProjectId : 1;
    api.getProjectDashboard(pid)
      .then((res) => {
        setData(res.data);
        setError(null);
      })
      .catch((err) => {
        console.error('Dashboard load error:', err);
        setError(err.response?.data?.detail || err.message || 'Unable to connect to backend assessment service.');
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchDashboard();
  }, [selectedProjectId]);

  if (loading && !data) {
    return (
      <div className="p-12 text-center text-slate-400 font-mono text-sm space-y-3">
        <Activity className="w-6 h-6 text-blue-500 animate-spin mx-auto mb-3" />
        <p>Loading assessment data...</p>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="p-12 text-center text-slate-400 font-mono text-sm space-y-4 max-w-md mx-auto">
        <AlertTriangle className="w-8 h-8 text-amber-500 mx-auto" />
        <div className="text-white font-bold text-base font-sans">Assessment Connection Error</div>
        <p className="text-xs text-slate-400 leading-relaxed font-sans">{error}</p>
        <button
          onClick={fetchDashboard}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg transition-all shadow-lg shadow-blue-600/30"
        >
          Retry Connection
        </button>
      </div>
    );
  }

  if (!data) return null;

  const severityBarData = [
    { name: 'Critical', count: data.critical_findings, color: '#ef4444' },
    { name: 'High', count: data.high_findings, color: '#f97316' },
    { name: 'Medium', count: data.medium_findings, color: '#eab308' },
    { name: 'Low', count: data.low_findings, color: '#3b82f6' },
  ];

  const workflowSteps = [
    { label: 'Targets', icon: Crosshair, to: '/targets', step: 'Step 1' },
    { label: 'Reconnaissance', icon: Search, to: '/recon', step: 'Step 2' },
    { label: 'Findings', icon: AlertTriangle, to: '/findings', step: 'Step 3' },
    { label: 'AI Analyst', icon: Bot, to: '/ai-analyst', step: 'Step 4' },
    { label: 'Reports', icon: FileText, to: '/reports', step: 'Step 5' },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-[#111622] border border-slate-800 p-6 rounded-xl shadow-lg">
        <div>
          <div className="flex items-center space-x-2">
            <span className="font-extrabold text-xl tracking-tight text-white">REDOPS <span className="text-blue-500">AI</span></span>
            <span className="text-slate-600">&bull;</span>
            <span className="text-sm font-semibold text-slate-300">{data.project_name}</span>
          </div>
          <h1 className="text-xs font-semibold text-blue-400 mt-1">
            AI-Assisted Penetration Testing & Attack-Surface Analysis Platform
          </h1>
          <p className="text-[11px] text-slate-400 mt-0.5 font-mono">
            Developed by <span className="text-slate-300 font-semibold">Hardeep Singh</span> &bull; Security Assessment Overview
          </p>
        </div>
        <div className="flex items-center space-x-2 bg-emerald-950/60 border border-emerald-800/80 px-3.5 py-1.5 rounded-lg text-emerald-400 text-xs font-semibold self-start md:self-auto shrink-0">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span>
          <span>Authorized Lab Scope Active</span>
        </div>
      </div>

      {/* Assessment Workflow Stepper */}
      <div className="bg-[#111622] border border-slate-800 p-5 rounded-xl shadow-lg">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Assessment Workflow (Viva Demo)</h3>
          <span className="text-[11px] font-mono text-blue-400">Click any stage to navigate</span>
        </div>
        <div className="flex items-center justify-between">
          {workflowSteps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <React.Fragment key={step.label}>
                <button
                  onClick={() => navigate(step.to)}
                  className="flex flex-col items-center space-y-1.5 px-3 py-2 rounded-lg transition-all cursor-pointer hover:bg-slate-800/80 group"
                >
                  <span className="text-[9px] font-mono uppercase text-slate-500 font-bold group-hover:text-blue-400">{step.step}</span>
                  <div className="p-2.5 rounded-lg bg-slate-800 text-blue-400 group-hover:bg-blue-600 group-hover:text-white transition-all shadow-md">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-[11px] font-bold tracking-tight text-slate-300 group-hover:text-white">
                    {step.label}
                  </span>
                </button>
                {idx < workflowSteps.length - 1 && (
                  <ArrowRight className="w-4 h-4 text-slate-600 shrink-0" />
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>

      {/* 4 KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Card 1: Authorized Targets */}
        <div className="bg-[#111622] border border-slate-800 p-4 rounded-xl space-y-2 hover:border-blue-900/60 transition-all">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase font-semibold">
            <span>Authorized Targets</span>
            <Crosshair className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-black text-white font-mono">{data.total_targets}</div>
          <div className="text-[10px] text-slate-400">Lab Hosts in Scope</div>
        </div>

        {/* Card 2: Security Findings */}
        <div className="bg-amber-950/20 border border-amber-900/60 p-4 rounded-xl space-y-2">
          <div className="flex items-center justify-between text-amber-400 text-xs uppercase font-semibold">
            <span>Findings</span>
            <ShieldAlert className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-black text-amber-400 font-mono">{data.total_findings}</div>
          <div className="text-[10px] text-amber-300/70">Security Issues Discovered</div>
        </div>

        {/* Card 3: High/Critical Findings */}
        <div className="bg-red-950/20 border border-red-900/60 p-4 rounded-xl space-y-2">
          <div className="flex items-center justify-between text-red-400 text-xs uppercase font-semibold">
            <span>High / Critical</span>
            <AlertTriangle className="w-4 h-4 text-red-400" />
          </div>
          <div className="text-2xl font-black text-red-400 font-mono">{data.critical_findings + data.high_findings}</div>
          <div className="text-[10px] text-red-300/70">Priority Issues</div>
        </div>

        {/* Card 4: Recent Scans */}
        <div className="bg-[#111622] border border-slate-800 p-4 rounded-xl space-y-2 hover:border-cyan-900/60 transition-all">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase font-semibold">
            <span>Scans Completed</span>
            <Search className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-black text-white font-mono">{data.total_scans}</div>
          <div className="text-[10px] text-slate-400">Reconnaissance Runs</div>
        </div>
      </div>

      {/* Recent Scans */}
      <div className="bg-[#111622] border border-slate-800 p-5 rounded-xl space-y-3">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center space-x-2">
            <Search className="w-4 h-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-slate-200">Recent Reconnaissance Scans</h3>
          </div>
          <span className="px-2.5 py-0.5 rounded bg-emerald-950/60 text-emerald-400 border border-emerald-800/60 text-[10px] font-bold">
            Authorized Lab Scope
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {data.recent_scans.map((s) => (
            <div key={s.id} className="bg-slate-900/60 border border-slate-800/80 p-3.5 rounded-lg space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-bold flex items-center space-x-1">
                  <CheckCircle className="w-3 h-3" />
                  <span>✓ Completed</span>
                </span>
                <span className="font-mono text-[10px] text-slate-400">{s.duration || '8s'}</span>
              </div>
              <div className="font-mono font-bold text-white text-sm">Target: {s.target_ip}</div>
              <div className="flex items-center justify-between text-slate-400 text-[11px] font-mono">
                <span>Type: {s.scan_type}</span>
                <span className="text-cyan-400 font-bold">Open ports: {s.open_ports ?? 4}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 2 Charts Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Chart 1: Findings by Severity */}
        <div className="bg-[#111622] border border-slate-800 p-5 rounded-xl space-y-3">
          <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Findings by Severity</h3>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={severityBarData}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} allowDecimals={false} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', fontSize: '12px' }} />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {severityBarData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: Risk Distribution */}
        <div className="bg-[#111622] border border-slate-800 p-5 rounded-xl space-y-3">
          <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Risk Distribution</h3>
          <div className="h-52 flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.risk_distribution}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={70}
                  paddingAngle={4}
                >
                  {data.risk_distribution.map((entry, index) => (
                    <Cell key={`pie-cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', fontSize: '12px' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
