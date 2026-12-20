import React, { useEffect, useRef, useState } from 'react';
import cytoscape from 'cytoscape';
import type { AttackSurfaceGraph, AttackSurfaceNode } from '../types';
import { api } from '../services/api';
import { GitFork, Sparkles, Maximize2, Minimize2, X } from 'lucide-react';

interface GraphPageProps {
  selectedProjectId: number;
}

export const GraphPage: React.FC<GraphPageProps> = ({ selectedProjectId }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  const [graphData, setGraphData] = useState<AttackSurfaceGraph | null>(null);
  const [selectedNode, setSelectedNode] = useState<AttackSurfaceNode | null>(null);
  
  // Risk View & Presentation Mode Toggles
  const [isRiskPathView, setIsRiskPathView] = useState(false);
  const [isPresentationMode, setIsPresentationMode] = useState(false);

  // Filters
  const [nodeTypeFilter, setNodeTypeFilter] = useState<string>('ALL');
  const [riskFilter, setRiskFilter] = useState<string>('ALL');

  // AI Attack Surface Summary
  const [aiSummary, setAiSummary] = useState<any | null>(null);
  const [aiLoading, setAiLoading] = useState(false);

  const loadGraph = () => {
    api.getAttackSurfaceGraph(selectedProjectId).then((res) => {
      setGraphData(res.data);
    });
  };

  useEffect(() => {
    loadGraph();
  }, [selectedProjectId]);

  useEffect(() => {
    if (!containerRef.current || !graphData) return;

    // Filter nodes and edges dynamically based on state
    let filteredNodes = graphData.nodes.filter((n) => {
      if (nodeTypeFilter !== 'ALL' && n.type !== nodeTypeFilter) return false;
      if (riskFilter !== 'ALL' && n.risk.toUpperCase() !== riskFilter.toUpperCase()) return false;
      return true;
    });

    const allowedNodeIds = new Set(filteredNodes.map((n) => n.id));
    let filteredEdges = graphData.edges.filter(
      (e) => allowedNodeIds.has(e.source) && allowedNodeIds.has(e.target)
    );

    const elements = [
      ...filteredNodes.map((n) => ({
        data: {
          id: n.id,
          label: n.label,
          nodeType: n.type,
          risk: n.risk,
          metadata: n.metadata,
          isHighRisk: ['CRITICAL', 'HIGH'].includes(n.risk.toUpperCase())
        }
      })),
      ...filteredEdges.map((e) => ({
        data: {
          id: e.id,
          source: e.source,
          target: e.target,
          label: e.label || ''
        }
      }))
    ];

    if (cyRef.current) {
      cyRef.current.destroy();
    }

    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'color': '#f8fafc',
            'font-size': '10px',
            'font-family': 'monospace',
            'text-valign': 'bottom',
            'text-margin-y': 5,
            'background-color': '#1e293b',
            'border-width': 2,
            'border-color': '#475569',
            'width': 35,
            'height': 35
          }
        },
        // Accessibility Node Shapes
        { selector: 'node[nodeType = "PROJECT"]', style: { 'shape': 'hexagon', 'background-color': '#3b82f6', 'border-color': '#60a5fa' } },
        { selector: 'node[nodeType = "TARGET"]', style: { 'shape': 'ellipse', 'background-color': '#0284c7', 'border-color': '#38bdf8' } },
        { selector: 'node[nodeType = "PORT"]', style: { 'shape': 'diamond', 'background-color': '#0f766e', 'border-color': '#2dd4bf' } },
        { selector: 'node[nodeType = "SERVICE"]', style: { 'shape': 'round-rectangle', 'background-color': '#0369a1', 'border-color': '#38bdf8' } },
        { selector: 'node[nodeType = "FINDING"]', style: { 'shape': 'octagon', 'background-color': '#b91c1c', 'border-color': '#ef4444' } },
        { selector: 'node[nodeType = "TECHNIQUE"]', style: { 'shape': 'star', 'background-color': '#d97706', 'border-color': '#fbbf24' } },

        // Risk Path Highlight Mode
        {
          selector: 'node[?isHighRisk]',
          style: {
            'border-width': isRiskPathView ? 4 : 2,
            'border-color': isRiskPathView ? '#ef4444' : '#f87171',
            'border-style': isRiskPathView ? 'double' : 'solid'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#334155',
            'target-arrow-color': '#334155',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '8px',
            'color': '#64748b'
          }
        }
      ],
      layout: {
        name: 'breadthfirst',
        directed: true,
        padding: 40,
        spacingFactor: 1.2
      }
    });

    cy.on('tap', 'node', (evt) => {
      const n = evt.target;
      setSelectedNode({
        id: n.data('id'),
        label: n.data('label'),
        type: n.data('nodeType'),
        risk: n.data('risk'),
        metadata: n.data('metadata')
      });
    });

    cyRef.current = cy;
  }, [graphData, nodeTypeFilter, riskFilter, isRiskPathView]);

  const handleFocusNode = () => {
    if (!cyRef.current || !selectedNode) return;
    const nodeEl = cyRef.current.getElementById(selectedNode.id);
    if (nodeEl) {
      cyRef.current.animate({
        center: { eles: nodeEl },
        zoom: 1.5,
        duration: 500
      });
    }
  };

  const handleFetchAIAttackSurfaceSummary = () => {
    setAiLoading(true);
    api.getAIAttackSurfaceSummary(selectedProjectId)
      .then(res => setAiSummary(res.data))
      .catch(err => alert(`AI Summary error: ${err.message}`))
      .finally(() => setAiLoading(false));
  };

  return (
    <div className={`space-y-6 ${isPresentationMode ? 'fixed inset-0 z-50 bg-[#0a0d14] p-6 overflow-y-auto' : ''}`}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <GitFork className="w-5 h-5 text-blue-400" />
            <span>Attack Surface Visualization & Potential Risk Path Engine</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">Interactive Cytoscape.js topology visualizing enumerated hosts, open ports, services, findings, and MITRE ATT&CK mappings.</p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setIsRiskPathView(!isRiskPathView)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold font-mono transition-all ${
              isRiskPathView ? 'bg-red-950 text-red-400 border border-red-800' : 'bg-slate-800 text-slate-300 border border-slate-700'
            }`}
          >
            {isRiskPathView ? '⚡ POTENTIAL RISK PATH VIEW' : 'DEFAULT TOPOLOGY'}
          </button>

          <button
            onClick={handleFetchAIAttackSurfaceSummary}
            disabled={aiLoading}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded-lg flex items-center space-x-1.5 shadow-lg shadow-blue-600/20"
          >
            <Sparkles className="w-4 h-4" />
            <span>ASK AI ABOUT ATTACK SURFACE</span>
          </button>

          <button
            onClick={() => setIsPresentationMode(!isPresentationMode)}
            className="px-3 py-1.5 bg-slate-800 text-slate-200 border border-slate-700 font-bold text-xs rounded-lg flex items-center space-x-1"
          >
            {isPresentationMode ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
            <span>{isPresentationMode ? 'Exit Presentation' : 'Presentation Mode'}</span>
          </button>
        </div>
      </div>

      {/* AI Attack Surface Summary Banner */}
      {aiSummary && (
        <div className="bg-[#111622] border border-blue-900/80 rounded-xl p-5 space-y-3 shadow-2xl">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-blue-400" />
              <span>AI Attack Surface Posture Summary</span>
            </h3>
            <button onClick={() => setAiSummary(null)} className="text-slate-400 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
          <p className="text-xs text-slate-200">{aiSummary.summary}</p>
          <div className="grid grid-cols-2 gap-3 text-xs font-mono">
            <div className="p-3 bg-slate-950 rounded border border-slate-800 space-y-1">
              <strong className="text-amber-400 block text-[11px]">Key Exposures:</strong>
              {aiSummary.key_exposures.map((exp: string, i: number) => (
                <div key={i} className="text-slate-300">&bull; {exp}</div>
              ))}
            </div>
            <div className="p-3 bg-slate-950 rounded border border-slate-800 space-y-1">
              <strong className="text-emerald-400 block text-[11px]">Recommended Priorities:</strong>
              {aiSummary.recommended_priorities.map((pri: string, i: number) => (
                <div key={i} className="text-slate-300">&bull; {pri}</div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Summary KPI Bar (Section 6 Requirement) */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3 font-mono text-xs">
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">TARGETS</span><strong className="text-blue-400 text-lg">{graphData?.metadata.targets || 0}</strong></div>
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">OPEN PORTS</span><strong className="text-cyan-400 text-lg">{graphData?.metadata.ports || 0}</strong></div>
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">SERVICES</span><strong className="text-emerald-400 text-lg">{graphData?.metadata.services || 0}</strong></div>
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">FINDINGS</span><strong className="text-amber-400 text-lg">{graphData?.metadata.findings || 0}</strong></div>
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">HIGH/CRITICAL</span><strong className="text-red-400 text-lg">{graphData?.nodes.filter(n => ['CRITICAL', 'HIGH'].includes(n.risk.toUpperCase())).length || 0}</strong></div>
        <div className="bg-[#111622] border border-slate-800 p-3 rounded-lg"><span className="text-slate-400 block text-[10px]">MITRE TECHNIQUES</span><strong className="text-amber-300 text-lg">{graphData?.metadata.techniques || 0}</strong></div>
      </div>

      {/* Toolbar & Filters */}
      <div className="bg-[#111622] border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center space-x-3">
          <label className="text-xs font-semibold text-slate-300">Node Type:</label>
          <select
            value={nodeTypeFilter}
            onChange={(e) => setNodeTypeFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1 text-xs text-white font-mono"
          >
            <option value="ALL">All Nodes</option>
            <option value="PROJECT">Project</option>
            <option value="TARGET">Target</option>
            <option value="PORT">Port</option>
            <option value="SERVICE">Service</option>
            <option value="FINDING">Finding</option>
            <option value="TECHNIQUE">Technique</option>
          </select>

          <label className="text-xs font-semibold text-slate-300 ml-3">Risk Level:</label>
          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1 text-xs text-white font-mono"
          >
            <option value="ALL">All Severities</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
            <option value="Informational">Informational</option>
          </select>

          <button
            onClick={() => { setNodeTypeFilter('ALL'); setRiskFilter('ALL'); }}
            className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg"
          >
            Reset Filters
          </button>
        </div>

        {/* Legend */}
        <div className="flex items-center space-x-3 text-[11px] font-mono text-slate-400">
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-blue-500 rotate-45 inline-block"></span><span>Project</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-sky-500 rounded-full inline-block"></span><span>Target</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-teal-500 rotate-45 inline-block"></span><span>Port</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-red-500 rounded-sm inline-block"></span><span>Finding</span></span>
          <span className="flex items-center space-x-1"><span className="w-2.5 h-2.5 bg-amber-500 rounded-full inline-block"></span><span>Technique</span></span>
        </div>
      </div>

      {/* Main Canvas & Details Drawer (Grid Layout) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Cytoscape Canvas */}
        <div className="lg:col-span-8 bg-[#0b0f19] border border-slate-800 rounded-xl p-4 shadow-2xl relative">
          {isRiskPathView && (
            <div className="absolute top-4 left-4 z-10 bg-red-950/80 border border-red-800/80 px-3 py-1.5 rounded-lg text-xs font-mono font-bold text-red-300 shadow-xl">
              ⚡ Potential Risk Path View — Non-Exploitative Analysis
            </div>
          )}
          <div ref={containerRef} className="w-full h-[550px]" />
        </div>

        {/* Selected Node Details Drawer */}
        <div className="lg:col-span-4 bg-[#111622] border border-slate-800 rounded-xl p-5 space-y-4 shadow-xl text-xs font-mono">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-white font-sans">Node Inspector</h3>
            {selectedNode && (
              <button onClick={handleFocusNode} className="px-2.5 py-1 bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs rounded">
                Focus Node
              </button>
            )}
          </div>

          {selectedNode ? (
            <div className="space-y-4">
              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">NODE TYPE</span>
                <div className="font-bold text-cyan-400">{selectedNode.type}</div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">LABEL / TITLE</span>
                <div className="font-bold text-white">{selectedNode.label}</div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">RISK RATING</span>
                <div className="font-bold text-amber-400">{selectedNode.risk}</div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <span className="text-slate-400 text-[10px]">NODE METADATA</span>
                <pre className="text-[10px] text-slate-300 p-2 bg-slate-900 rounded overflow-x-auto">
                  {JSON.stringify(selectedNode.metadata, null, 2)}
                </pre>
              </div>
            </div>
          ) : (
            <div className="py-24 text-center text-slate-500 font-sans">
              Click any graph node to inspect details and risk mappings.
            </div>
          )}
        </div>

      </div>
    </div>
  );
};
