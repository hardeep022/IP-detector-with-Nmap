import React, { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';
import type { Target, Service, Finding, AttackSurfaceGraph as AttackSurfaceGraphType } from '../types';
import { api } from '../services/api';

interface GraphProps {
  targets?: Target[];
  services?: Service[];
  findings?: Finding[];
  projectId?: number;
  height?: string;
}

export const AttackSurfaceGraph: React.FC<GraphProps> = ({
  targets = [],
  services = [],
  findings = [],
  projectId,
  height = '550px'
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    if (projectId) {
      api.getAttackSurfaceGraph(projectId).then((res) => {
        if (!containerRef.current) return;
        const data: AttackSurfaceGraphType = res.data;
        const elements = [
          ...data.nodes.map((n) => ({
            data: {
              id: n.id,
              label: n.label,
              nodeType: n.type,
              risk: n.risk
            }
          })),
          ...data.edges.map((e) => ({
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

        cyRef.current = cytoscape({
          container: containerRef.current,
          elements,
          style: [
            {
              selector: 'node',
              style: {
                label: 'data(label)',
                color: '#f8fafc',
                'font-size': '10px',
                'font-family': 'monospace',
                'text-valign': 'bottom',
                'text-margin-y': 5,
                'background-color': '#1e293b',
                'border-width': 2,
                'border-color': '#475569',
                width: 35,
                height: 35
              }
            },
            { selector: 'node[nodeType = "PROJECT"]', style: { shape: 'hexagon', 'background-color': '#3b82f6', 'border-color': '#60a5fa' } },
            { selector: 'node[nodeType = "TARGET"]', style: { shape: 'ellipse', 'background-color': '#0284c7', 'border-color': '#38bdf8' } },
            { selector: 'node[nodeType = "PORT"]', style: { shape: 'diamond', 'background-color': '#0f766e', 'border-color': '#2dd4bf' } },
            { selector: 'node[nodeType = "SERVICE"]', style: { shape: 'round-rectangle', 'background-color': '#0369a1', 'border-color': '#38bdf8' } },
            { selector: 'node[nodeType = "FINDING"]', style: { shape: 'octagon', 'background-color': '#b91c1c', 'border-color': '#ef4444' } },
            { selector: 'node[nodeType = "TECHNIQUE"]', style: { shape: 'star', 'background-color': '#d97706', 'border-color': '#fbbf24' } },
            {
              selector: 'edge',
              style: {
                width: 1.5,
                'line-color': '#334155',
                'target-arrow-color': '#334155',
                'target-arrow-shape': 'triangle',
                'curve-style': 'bezier'
              }
            }
          ],
          layout: {
            name: 'breadthfirst',
            directed: true,
            padding: 20
          }
        });
      }).catch(() => {
        // Fallback gracefully
      });
      return;
    }

    const elements: cytoscape.ElementDefinition[] = [];

    // Root Node
    elements.push({
      data: { id: 'root', label: 'RedOps Lab Scope', type: 'root' }
    });

    // Target Nodes
    targets.forEach((t) => {
      elements.push({
        data: { id: `target-${t.id}`, label: t.ip_address, sublabel: t.hostname || 'Target Node', type: 'target' }
      });
      elements.push({
        data: { source: 'root', target: `target-${t.id}` }
      });
    });

    // Service Nodes
    services.forEach((s) => {
      const svcNodeId = `svc-${s.id}`;
      elements.push({
        data: { id: svcNodeId, label: `:${s.port} (${s.service_name || s.service})`, sublabel: `${s.product || ''} ${s.version || ''}`.trim(), type: 'service' }
      });
      elements.push({
        data: { source: `target-${s.target_id}`, target: svcNodeId }
      });
    });

    // Finding Nodes
    findings.forEach((f) => {
      const findNodeId = `finding-${f.id}`;
      const parentSvcId = f.service_id || f.port_id ? `svc-${f.service_id || f.port_id}` : `target-${f.target_id}`;

      elements.push({
        data: { id: findNodeId, label: f.title, severity: f.severity, type: 'finding' }
      });
      elements.push({
        data: { source: parentSvcId, target: findNodeId }
      });
    });

    if (cyRef.current) {
      cyRef.current.destroy();
    }

    cyRef.current = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'background-color': '#1e293b',
            'border-width': 2,
            'border-color': '#3b82f6',
            'label': 'data(label)',
            'color': '#f8fafc',
            'font-size': '11px',
            'text-valign': 'center',
            'text-halign': 'center',
            width: '120px',
            height: '40px',
            shape: 'round-rectangle',
            padding: '10px'
          }
        },
        {
          selector: 'node[type = "root"]',
          style: {
            'background-color': '#1e1b4b',
            'border-color': '#6366f1',
            'font-weight': 'bold',
            width: '140px',
            height: '45px'
          }
        },
        {
          selector: 'node[type = "target"]',
          style: {
            'background-color': '#0f172a',
            'border-color': '#06b6d4',
            color: '#38bdf8',
            'font-weight': 'bold'
          }
        },
        {
          selector: 'node[type = "service"]',
          style: {
            'background-color': '#172554',
            'border-color': '#3b82f6',
            color: '#93c5fd'
          }
        },
        {
          selector: 'node[type = "finding"]',
          style: {
            'background-color': '#450a0a',
            'border-color': '#ef4444',
            color: '#fca5a5'
          }
        },
        {
          selector: 'edge',
          style: {
            width: 1.5,
            'line-color': '#334155',
            'target-arrow-color': '#334155',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier'
          }
        }
      ],
      layout: {
        name: 'breadthfirst',
        directed: true,
        padding: 20
      }
    });

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
      }
    };
  }, [targets, services, findings, projectId]);

  return (
    <div style={{ height }} className="w-full bg-[#0a0d14] border border-slate-800 rounded-xl overflow-hidden relative">
      <div className="absolute top-4 left-4 z-10 bg-slate-900/90 border border-slate-800 p-3 rounded-lg text-xs space-y-1.5 backdrop-blur-sm">
        <div className="font-bold text-slate-300 mb-1">Graph Legend</div>
        <div className="flex items-center space-x-2"><span className="w-3 h-3 rounded bg-indigo-900 border border-indigo-500"></span><span className="text-slate-400">Lab Scope Root</span></div>
        <div className="flex items-center space-x-2"><span className="w-3 h-3 rounded bg-slate-900 border border-cyan-500"></span><span className="text-slate-400">Target Asset</span></div>
        <div className="flex items-center space-x-2"><span className="w-3 h-3 rounded bg-blue-950 border border-blue-500"></span><span className="text-slate-400">Enumerated Service</span></div>
        <div className="flex items-center space-x-2"><span className="w-3 h-3 rounded bg-red-950 border border-red-500"></span><span className="text-slate-400">Security Finding</span></div>
      </div>
      <div ref={containerRef} className="w-full h-full" />
    </div>
  );
};
