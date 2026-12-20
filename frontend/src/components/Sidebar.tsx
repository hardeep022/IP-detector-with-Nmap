import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  ShieldAlert,
  LayoutDashboard,
  Crosshair,
  Search,
  AlertTriangle,
  FileText,
  CheckCircle,
  Bot,
  GraduationCap
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const navItems = [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/targets', label: 'Targets', icon: Crosshair },
    { to: '/recon', label: 'Reconnaissance', icon: Search },
    { to: '/findings', label: 'Findings', icon: AlertTriangle },
    { to: '/ai-analyst', label: 'AI Analyst', icon: Bot },
    { to: '/reports', label: 'Reports', icon: FileText },
  ];

  return (
    <aside className="w-64 bg-[#0d121f] border-r border-slate-800/80 flex flex-col shrink-0 h-screen sticky top-0">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800/80 flex items-center space-x-3">
        <div className="p-2 bg-blue-600/20 border border-blue-500/40 rounded-xl text-blue-400">
          <ShieldAlert className="w-6 h-6" />
        </div>
        <div>
          <h1 className="font-extrabold text-base tracking-tight text-white flex items-center space-x-1">
            <span>REDOPS</span>
            <span className="text-blue-500">AI</span>
          </h1>
          <p className="text-[10px] uppercase font-mono tracking-widest text-slate-400">Security Lab Platform</p>
        </div>
      </div>

      {/* Lab Mode Safeguard Pill */}
      <div className="px-4 py-3 border-b border-slate-800/50 bg-slate-900/40">
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg bg-emerald-950/40 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
          <CheckCircle className="w-3.5 h-3.5" />
          <span>Authorized Lab Scope</span>
        </div>
      </div>

      {/* Nav Menu */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }: { isActive: boolean }) =>
                `flex items-center space-x-3 px-3.5 py-2.5 rounded-lg text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20 font-semibold'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-950/40 text-[11px] text-slate-400 space-y-1">
        <div className="flex items-center space-x-1.5 font-mono">
          <GraduationCap className="w-3.5 h-3.5 text-blue-400" />
          <span>Authorized Lab Edition</span>
        </div>
        <p className="text-[10px] text-slate-500 font-mono">Developed by Hardeep Singh</p>
      </div>
    </aside>
  );
};
