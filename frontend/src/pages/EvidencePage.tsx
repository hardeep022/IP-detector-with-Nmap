import React, { useEffect, useState } from 'react';
import type { Evidence } from '../types';
import { api } from '../services/api';
import { Database, Code, Plus } from 'lucide-react';

export const EvidencePage: React.FC = () => {
  const [evidences, setEvidences] = useState<Evidence[]>([]);
  const [showModal, setShowModal] = useState(false);

  const [title, setTitle] = useState('');
  const [contentType, setContentType] = useState('scan_log');
  const [data, setData] = useState('');

  const loadData = () => {
    api.getEvidence().then((res) => setEvidences(res.data));
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    api.createEvidence({
      title,
      content_type: contentType,
      data,
      file_reference: `${title.toLowerCase().replace(/\s+/g, '_')}.log`
    }).then(() => {
      setShowModal(false);
      setTitle('');
      setData('');
      loadData();
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <Database className="w-5 h-5 text-blue-400" />
            <span>Evidence Locker</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Store raw scan output, configuration logs, proof notes, and screenshot metadata.</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/30 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Add Evidence Item</span>
        </button>
      </div>

      {/* Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {evidences.map((e) => (
          <div key={e.id} className="bg-[#111622] border border-slate-800 rounded-xl p-5 space-y-3 shadow-lg">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Code className="w-4 h-4 text-blue-400" />
                <h3 className="text-sm font-bold text-white">{e.title}</h3>
              </div>
              <span className="text-[10px] uppercase font-mono font-bold px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                {e.content_type}
              </span>
            </div>

            <pre className="p-3 bg-slate-950 border border-slate-800 rounded-lg font-mono text-xs text-slate-300 overflow-x-auto max-h-40">
              {e.data}
            </pre>

            <div className="flex items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-slate-800/60">
              <span>Ref: <code className="text-blue-400 font-mono">{e.file_reference || 'N/A'}</code></span>
              <span>Saved: {new Date(e.created_at).toLocaleDateString()}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <form onSubmit={handleCreate} className="bg-[#111622] border border-slate-800 rounded-xl max-w-lg w-full p-6 space-y-4 shadow-2xl">
            <h3 className="text-lg font-bold text-white">Add Evidence Artifact</h3>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Evidence Title</label>
              <input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Nmap FTP Banner Log"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Content Type</label>
              <select
                value={contentType}
                onChange={(e) => setContentType(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:border-blue-500 focus:outline-none"
              >
                <option value="scan_log">Scan Output Log</option>
                <option value="proof_text">Proof Text / Note</option>
                <option value="screenshot_ref">Screenshot Reference</option>
              </select>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Raw Evidence Data / Log</label>
              <textarea
                required
                value={data}
                onChange={(e) => setData(e.target.value)}
                placeholder="Paste raw log data or proof snippet"
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs font-mono text-white focus:border-blue-500 focus:outline-none h-32"
              />
            </div>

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
                Save Evidence
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
