import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import type { Project } from './types';
import { api } from './services/api';
import { Sidebar } from './components/Sidebar';
import { TopBar } from './components/TopBar';

import { DashboardPage } from './pages/DashboardPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { TargetsPage } from './pages/TargetsPage';
import { ReconPage } from './pages/ReconPage';
import { FindingsPage } from './pages/FindingsPage';
import { GraphPage } from './pages/GraphPage';
// import { MitrePage } from './pages/MitrePage';
import { AIAnalystPage } from './pages/AIAnalystPage';
import { EvidencePage } from './pages/EvidencePage';
import { ReportsPage } from './pages/ReportsPage';
import { ReportPreviewPage } from './pages/ReportPreviewPage';
import { PresentationPage } from './pages/PresentationPage';
import { SettingsPage } from './pages/SettingsPage';

const AppLayout: React.FC<{ projects: Project[]; selectedProjectId: number; onSelectProject: (id: number) => void }> = ({
  projects,
  selectedProjectId,
  onSelectProject
}) => {
  const location = useLocation();
  const isPresentation = location.pathname === '/presentation';

  if (isPresentation) {
    return <PresentationPage />;
  }

  return (
    <div className="flex min-h-screen bg-[#0a0d14] text-slate-100 selection:bg-blue-600 selection:text-white">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <TopBar
          projects={projects}
          selectedProjectId={selectedProjectId}
          onSelectProject={onSelectProject}
        />
        <main className="flex-1 p-6 overflow-y-auto">
          <Routes>
            <Route path="/" element={<DashboardPage selectedProjectId={selectedProjectId} />} />
            <Route path="/projects" element={<ProjectsPage onSelectProject={onSelectProject} />} />
            <Route path="/targets" element={<TargetsPage selectedProjectId={selectedProjectId} />} />
            <Route path="/recon" element={<ReconPage selectedProjectId={selectedProjectId} />} />
            <Route path="/findings" element={<FindingsPage selectedProjectId={selectedProjectId} />} />
            <Route path="/attack-surface" element={<GraphPage selectedProjectId={selectedProjectId} />} />
            <Route path="/graph" element={<GraphPage selectedProjectId={selectedProjectId} />} />
            {/* Hidden for simplified viva flow */}
            {/* <Route path="/mitre" element={<MitrePage selectedProjectId={selectedProjectId} />} /> */}
            <Route path="/ai-analyst" element={<AIAnalystPage selectedProjectId={selectedProjectId} />} />
            <Route path="/evidence" element={<EvidencePage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/reports/:id" element={<ReportPreviewPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </main>
        <footer className="py-2.5 px-6 border-t border-slate-800/80 bg-[#0d121f]/70 text-center text-[11px] text-slate-500 font-mono">
          &copy; 2026 Hardeep Singh &mdash; RedOps AI
        </footer>
      </div>
    </div>
  );
};

export const App: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number>(0);

  const loadProjects = () => {
    api.getProjects().then((res) => {
      setProjects(res.data);
      if (res.data.length > 0 && selectedProjectId === 0) {
        setSelectedProjectId(res.data[0].id);
      }
    });
  };

  useEffect(() => {
    loadProjects();
  }, []);

  return (
    <Router>
      <AppLayout
        projects={projects}
        selectedProjectId={selectedProjectId}
        onSelectProject={(id) => setSelectedProjectId(id)}
      />
    </Router>
  );
};

export default App;
