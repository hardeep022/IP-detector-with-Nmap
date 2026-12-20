import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import type { Project } from '../types';
import { api } from '../services/api';
import { FolderKanban, Plus, ShieldCheck, PlusCircle, Upload, Eye, GitFork, FileText } from 'lucide-react';

interface ProjectsPageProps {
  onSelectProject: (id: number) => void;
}

export const ProjectsPage: React.FC<ProjectsPageProps> = ({ onSelectProject }) => {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<Project[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [name, setName] = useState('');
  const [desc, setDesc] = useState('');
  const [isLab, setIsLab] = useState(true);

  const loadProjects = () => {
    api.getProjects().then((res) => setProjects(res.data));
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    if (!isLab) {
      alert("RedOps AI is restricted to authorized laboratory environments.");
      return;
    }
    api.createProject({
      name,
      description: desc,
      authorized_lab: isLab,
      status: "Active"
    }).then((res) => {
      setShowModal(false);
      setName('');
      setDesc('');
      loadProjects();
      if (res.data.id) onSelectProject(res.data.id);
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <FolderKanban className="w-5 h-5 text-blue-400" />
            <span>Security Assessment Projects</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Manage project scope boundaries, authorization status, and target groups.</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>New Assessment Project</span>
        </button>
      </div>

      {/* Projects List */}
      <div className="grid grid-cols-1 gap-6">
        {projects.map((p) => (
          <div key={p.id} className="bg-[#111622] border border-slate-800 rounded-xl p-6 space-y-4 hover:border-slate-700 transition-all shadow-xl">
            <div className="flex items-start justify-between">
              <div className="space-y-1">
                <div className="flex items-center space-x-3">
                  <h3 className="text-lg font-bold text-white">{p.name}</h3>
                  {p.authorized_lab ? (
                    <span className="px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-bold uppercase tracking-wider flex items-center space-x-1">
                      <ShieldCheck className="w-3 h-3" />
                      <span>AUTHORIZED LAB</span>
                    </span>
                  ) : (
                    <span className="px-2.5 py-0.5 rounded-full bg-red-950 text-red-400 border border-red-800 text-[10px] font-bold uppercase tracking-wider">
                      AUTHORIZATION REQUIRED
                    </span>
                  )}
                  <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                    {p.status}
                  </span>
                </div>
                <p className="text-xs text-slate-400">{p.description || 'University cybersecurity lab assessment project.'}</p>
              </div>
              
              <div className="text-right font-mono">
                <span className="text-xs text-slate-400">Risk Level: </span>
                <span className={`text-xs font-bold ${p.risk_level === 'Critical' ? 'text-red-400' : 'text-amber-400'}`}>
                  {p.risk_level || 'Medium'}
                </span>
              </div>
            </div>

            {/* Metrics Bar */}
            <div className="grid grid-cols-4 gap-4 bg-slate-900/60 border border-slate-800 p-3 rounded-lg text-center text-xs">
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Targets</div>
                <div className="font-bold text-white font-mono text-base">{p.target_count || 0}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Scans</div>
                <div className="font-bold text-cyan-400 font-mono text-base">{p.scan_count || 0}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Findings</div>
                <div className="font-bold text-amber-400 font-mono text-base">{p.finding_count || 0}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Last Activity</div>
                <div className="font-mono text-slate-300 text-xs mt-0.5">{new Date(p.updated_at || p.created_at).toLocaleDateString()}</div>
              </div>
            </div>

            {/* Quick Action Buttons */}
            <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-800/80">
              <button
                onClick={() => {
                  onSelectProject(p.id);
                  navigate('/targets');
                }}
                className="px-3 py-1.5 bg-blue-950/80 hover:bg-blue-900/80 text-blue-300 border border-blue-800/80 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
              >
                <PlusCircle className="w-3.5 h-3.5" />
                <span>Add Target</span>
              </button>

              <button
                onClick={() => {
                  onSelectProject(p.id);
                  navigate('/recon');
                }}
                className="px-3 py-1.5 bg-cyan-950/80 hover:bg-cyan-900/80 text-cyan-300 border border-cyan-800/80 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
              >
                <Upload className="w-3.5 h-3.5" />
                <span>Import Scan</span>
              </button>

              <button
                onClick={() => {
                  onSelectProject(p.id);
                  navigate('/findings');
                }}
                className="px-3 py-1.5 bg-amber-950/80 hover:bg-amber-900/80 text-amber-300 border border-amber-800/80 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
              >
                <Eye className="w-3.5 h-3.5" />
                <span>View Findings</span>
              </button>

              <button
                onClick={() => {
                  onSelectProject(p.id);
                  navigate('/graph');
                }}
                className="px-3 py-1.5 bg-indigo-950/80 hover:bg-indigo-900/80 text-indigo-300 border border-indigo-800/80 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
              >
                <GitFork className="w-3.5 h-3.5" />
                <span>Attack Surface</span>
              </button>

              <button
                onClick={() => {
                  onSelectProject(p.id);
                  navigate('/reports');
                }}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
              >
                <FileText className="w-3.5 h-3.5" />
                <span>Generate Report</span>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <form onSubmit={handleCreate} className="bg-[#111622] border border-slate-800 rounded-xl max-w-lg w-full p-6 space-y-4 shadow-2xl">
            <h3 className="text-lg font-bold text-white">Create Security Project</h3>
            
            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Project Name</label>
              <input
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. College Cybersecurity Lab"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Description</label>
              <textarea
                value={desc}
                onChange={(e) => setDesc(e.target.value)}
                placeholder="Brief assessment overview"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none h-20"
              />
            </div>

            <label className="flex items-center space-x-2 p-3 bg-slate-900 border border-slate-800 rounded-lg cursor-pointer">
              <input
                type="checkbox"
                checked={isLab}
                onChange={(e) => setIsLab(e.target.checked)}
                className="w-4 h-4 text-blue-600 rounded bg-slate-950 border-slate-700"
              />
              <span className="text-xs font-semibold text-slate-200">
                Mandatory Confirmation: Authorized Lab / Sandbox Scope Only
              </span>
            </label>

            <div className="flex justify-end space-x-3 pt-2">
              <button
                type="button"
                onClick={() => setShowModal(false)}
                className="px-4 py-2 bg-slate-800 text-slate-400 text-xs font-semibold rounded-lg hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg"
              >
                Create Project
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
