import axios from 'axios';
import type { Project, Target, Port, Finding, Scan, Evidence, ProjectDashboardData, AIAnalysisResult, ProjectAISummary, AIQuestionResponse, RiskBreakdown, AttackSurfaceGraph, MITRETechnique, FindingTechniqueMapping, ProjectMITRESummary, Report, DemoResetResult } from '../types';

const API_BASE_URL = 'http://localhost:8000/api';

export const api = {
  // Projects
  getProjects: () => axios.get<Project[]>(`${API_BASE_URL}/projects`),
  getProject: (id: number) => axios.get<Project>(`${API_BASE_URL}/projects/${id}`),
  createProject: (data: Partial<Project>) => axios.post<Project>(`${API_BASE_URL}/projects`, data),
  updateProject: (id: number, data: Partial<Project>) => axios.put<Project>(`${API_BASE_URL}/projects/${id}`, data),
  deleteProject: (id: number) => axios.delete(`${API_BASE_URL}/projects/${id}`),
  getProjectDashboard: (projectId: number) => axios.get<ProjectDashboardData>(`${API_BASE_URL}/projects/${projectId}/dashboard`),

  // Targets
  getTargets: (projectId?: number) => axios.get<Target[]>(`${API_BASE_URL}/targets`, { params: { project_id: projectId } }),
  getProjectTargets: (projectId: number) => axios.get<Target[]>(`${API_BASE_URL}/targets/project/${projectId}`),
  getTarget: (id: number) => axios.get<Target>(`${API_BASE_URL}/targets/${id}`),
  createTarget: (projectId: number, data: Partial<Target>) => axios.post<Target>(`${API_BASE_URL}/targets/project/${projectId}`, data),
  updateTarget: (id: number, data: Partial<Target>) => axios.put<Target>(`${API_BASE_URL}/targets/${id}`, data),
  deleteTarget: (id: number) => axios.delete(`${API_BASE_URL}/targets/${id}`),
  getTargetPorts: (targetId: number) => axios.get<Port[]>(`${API_BASE_URL}/targets/${targetId}/ports`),
  getTargetScans: (targetId: number) => axios.get<Scan[]>(`${API_BASE_URL}/targets/${targetId}/scans`),



  // Scans & Ports
  getScans: (projectId?: number, targetId?: number) => axios.get<Scan[]>(`${API_BASE_URL}/scans`, { params: { project_id: projectId, target_id: targetId } }),
  getProjectScans: (projectId: number) => axios.get<Scan[]>(`${API_BASE_URL}/scans/project/${projectId}`),
  getScan: (scanId: number) => axios.get<Scan>(`${API_BASE_URL}/scans/${scanId}`),
  getScanPorts: (scanId: number) => axios.get<Port[]>(`${API_BASE_URL}/scans/${scanId}/ports`),
  startProjectScan: (projectId: number, targetId: number, scanType: string = "BASIC") =>
    axios.post<Scan>(`${API_BASE_URL}/scans/project/${projectId}`, {
      target_id: targetId,
      scan_type: scanType,
      lab_environment_confirmed: true
    }),
  importNmapXml: (targetId: number, xmlContent: string, labConfirmed: boolean = true) => 
    axios.post<Scan>(`${API_BASE_URL}/scans/import-nmap`, {
      target_id: targetId,
      xml_content: xmlContent,
      lab_environment_confirmed: labConfirmed
    }),
  analyzeScan: (scanId: number) =>
    axios.post<{ status: string; message: string; findings_generated: number }>(`${API_BASE_URL}/findings/scan/${scanId}/analyze`),

  // Findings
  getFindings: (projectId?: number, targetId?: number, severity?: string, status?: string, source?: string) =>
    axios.get<Finding[]>(`${API_BASE_URL}/findings`, { params: { project_id: projectId, target_id: targetId, severity, status, source } }),
  getProjectFindings: (projectId: number, params?: { severity?: string; status?: string; source?: string; confidence?: string; sort_by?: string; search?: string }) =>
    axios.get<Finding[]>(`${API_BASE_URL}/findings/project/${projectId}`, { params }),
  getFinding: (id: number) => axios.get<Finding>(`${API_BASE_URL}/findings/${id}`),
  createFinding: (projectId: number, data: Partial<Finding>) => axios.post<Finding>(`${API_BASE_URL}/findings/project/${projectId}`, data),
  updateFinding: (id: number, data: Partial<Finding>) => axios.put<Finding>(`${API_BASE_URL}/findings/${id}`, data),
  deleteFinding: (id: number) => axios.delete(`${API_BASE_URL}/findings/${id}`),
  getRiskBreakdown: (findingId: number) => axios.get<RiskBreakdown>(`${API_BASE_URL}/findings/${findingId}/risk-breakdown`),
  recalculateRisk: (findingId: number) => axios.post<Finding>(`${API_BASE_URL}/findings/${findingId}/recalculate-risk`),
  getRules: () => axios.get<Array<{ rule_id: string; name: string; category: string; severity: string }>>(`${API_BASE_URL}/findings/rules`),

  // AI Security Analyst
  analyzeFinding: (findingId: number) =>
    axios.post<AIAnalysisResult>(`${API_BASE_URL}/ai/findings/${findingId}/ai-analysis`),
  getFindingAIHistory: (findingId: number) =>
    axios.get<AIAnalysisResult[]>(`${API_BASE_URL}/ai/findings/${findingId}/ai-analysis`),
  regenerateAIAnalysis: (findingId: number) =>
    axios.post<AIAnalysisResult>(`${API_BASE_URL}/ai/findings/${findingId}/ai-analysis/regenerate`),
  getProjectAISummary: (projectId: number) =>
    axios.post<ProjectAISummary>(`${API_BASE_URL}/ai/projects/${projectId}/ai-summary`),
  askAIQuestion: (projectId: number, question: string) =>
    axios.post<AIQuestionResponse>(`${API_BASE_URL}/ai/projects/${projectId}/ai-question`, { question }),

  // Stage 6 — Attack Surface & MITRE ATT&CK
  getAttackSurfaceGraph: (projectId: number) =>
    axios.get<AttackSurfaceGraph>(`${API_BASE_URL}/projects/${projectId}/attack-surface/graph`),
  getAIAttackSurfaceSummary: (projectId: number) =>
    axios.post<{ summary: string; key_exposures: string[]; high_risk_nodes: string[]; relevant_techniques: string[]; recommended_priorities: string[]; limitations: string[] }>(`${API_BASE_URL}/projects/${projectId}/ai-attack-surface-summary`),
  getProjectMITRESummary: (projectId: number) =>
    axios.get<ProjectMITRESummary>(`${API_BASE_URL}/projects/${projectId}/mitre`),
  getMITRETechniques: () =>
    axios.get<MITRETechnique[]>(`${API_BASE_URL}/mitre/techniques`),
  getMITRETechniqueDetail: (techniqueId: string) =>
    axios.get<{ id: number; technique_id: string; name: string; tactic: string; description: string; url: string; mapped_findings: Array<{ id: number; title: string; severity: string; target_host: string }>; mapped_targets: string[]; disclaimer: string }>(`${API_BASE_URL}/mitre/techniques/${techniqueId}`),
  getFindingMITREMappings: (findingId: number) =>
    axios.get<FindingTechniqueMapping[]>(`${API_BASE_URL}/findings/${findingId}/mitre`),
  addFindingMITREMapping: (findingId: number, data: { technique_id: string; confidence?: string; mapping_source?: string; rationale?: string }) =>
    axios.post<{ status: string; id: number; technique_id: string }>(`${API_BASE_URL}/findings/${findingId}/mitre`, data),
  deleteFindingMITREMapping: (findingId: number, mappingId: number) =>
    axios.delete(`${API_BASE_URL}/findings/${findingId}/mitre/${mappingId}`),

  // Evidence
  getEvidence: (projectId?: number, targetId?: number, findingId?: number) =>
    axios.get<Evidence[]>(`${API_BASE_URL}/evidence`, { params: { project_id: projectId, target_id: targetId, finding_id: findingId } }),
  createEvidence: (data: Partial<Evidence>) => axios.post<Evidence>(`${API_BASE_URL}/evidence`, data),

  // Reports (Stage 7)
  getProjectReports: (projectId: number) =>
    axios.get<Report[]>(`${API_BASE_URL}/reports/projects/${projectId}/reports`),
  createReport: (projectId: number, name: string, format: string = 'BOTH') =>
    axios.post<Report>(`${API_BASE_URL}/reports/projects/${projectId}/reports`, { name, format }),
  getReport: (reportId: number) =>
    axios.get<Report>(`${API_BASE_URL}/reports/reports/${reportId}`),
  deleteReport: (reportId: number) =>
    axios.delete(`${API_BASE_URL}/reports/reports/${reportId}`),
  getReportHtmlUrl: (reportId: number) => `${API_BASE_URL}/reports/reports/${reportId}/html`,
  getReportPdfUrl: (reportId: number) => `${API_BASE_URL}/reports/reports/${reportId}/pdf`,

  // Demo Reset (Stage 7)
  resetDemoData: () =>
    axios.post<DemoResetResult>(`${API_BASE_URL}/demo/reset`)
};
