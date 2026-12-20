import React from 'react';
import type { Project } from '../types';
import { ShieldCheck, User, ChevronDown } from 'lucide-react';

interface TopBarProps {
  projects: Project[];
  selectedProjectId: number;
  onSelectProject: (id: number) => void;
}

export const TopBar: React.FC<TopBarProps> = ({ projects, selectedProjectId, onSelectProject }) => {
  const activeProject = projects.find((p) => p.id === selectedProjectId) || projects[0];

  return (
    <header className="h-16 bg-[#0d121f] border-b border-slate-800/80 px-6 flex items-center justify-between sticky top-0 z-30 shadow-md">
      {/* Left: Project Selector */}
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-2">
          <span className="text-xs font-semibold text-slate-400">Current Scope:</span>
          <div className="relative">
            <select
              value={selectedProjectId}
              onChange={(e) => onSelectProject(Number(e.target.value))}
              className="bg-slate-900 border border-slate-700/80 rounded-lg pl-3 pr-8 py-1.5 text-xs text-blue-400 font-bold focus:outline-none focus:border-blue-500 appearance-none cursor-pointer"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} {p.authorized_lab ? '(Authorized Lab)' : ''}
                </option>
              ))}
            </select>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2.5 top-2.5 pointer-events-none" />
          </div>
        </div>

        {/* Authorization Badge */}
        {activeProject?.authorized_lab ? (
          <span className="px-2.5 py-0.5 rounded-full bg-emerald-950/80 text-emerald-400 border border-emerald-800/80 text-[10px] font-bold uppercase tracking-wider flex items-center space-x-1">
            <ShieldCheck className="w-3 h-3" />
            <span>AUTHORIZED LAB</span>
          </span>
        ) : (
          <span className="px-2.5 py-0.5 rounded-full bg-red-950/80 text-red-400 border border-red-800/80 text-[10px] font-bold uppercase tracking-wider">
            AUTHORIZATION REQUIRED
          </span>
        )}
      </div>

      {/* Right: Status Pill & Profile */}
      <div className="flex items-center space-x-4 text-xs">
        {/* User Profile */}
        <div className="flex items-center space-x-2 pl-3 border-l border-slate-800">
          <div className="w-7 h-7 rounded-full bg-blue-900/60 border border-blue-600/80 flex items-center justify-center text-blue-300 font-bold text-xs">
            <User className="w-4 h-4" />
          </div>
          <div className="hidden md:block">
            <div className="font-bold text-white text-xs leading-none">Security Analyst</div>
            <div className="text-[10px] text-slate-400 mt-0.5">Lab Scope</div>
          </div>
        </div>
      </div>
    </header>
  );
};
