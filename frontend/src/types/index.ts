export interface Project {
  id: number;
  name: string;
  description?: string;
  authorized_lab: boolean;
  status: string;
  created_at: string;
  updated_at: string;
  target_count?: number;
  scan_count?: number;
  finding_count?: number;
  risk_level?: string;

  // Compatibility fields
  authorized_target_desc?: string;
  is_lab_environment?: boolean;
}

export interface Target {
  id: number;
  project_id: number;
  host: string;
  target_type: string;
  description?: string;
  authorized: boolean;
  notes?: string;
  created_at: string;
  port_count?: number;
  service_count?: number;
  finding_count?: number;
  risk_score?: number;

  // Compatibility fields
  ip_address?: string;
  hostname?: string;
  is_authorized?: boolean;
  data_classification?: 'LIVE_AUTHORIZED' | 'SIMULATED_DEMO';
}

export interface Port {
  id: number;
  scan_id?: number;
  target_id: number;
  port: number;
  protocol: string;
  state: string;
  service: string;
  product?: string;
  version?: string;
  created_at: string;

  // Compatibility alias
  service_name?: string;
}

export type Service = Port;

export interface Finding {
  id: number;
  project_id: number;
  target_id: number;
  port_id?: number;
  service_id?: number;
  rule_id?: string;
  fingerprint?: string;
  title: string;
  description: string;
  severity: 'Critical' | 'High' | 'Medium' | 'Low' | 'Informational';
  risk_score: number;
  confidence: 'High' | 'Medium' | 'Low';
  evidence?: string;
  impact?: string;
  recommendation?: string;
  source: string; // scanner, rule_engine, manual, ai, simulated
  status: string; // open, investigating, confirmed, false_positive, resolved
  created_at: string;
  updated_at: string;
  
  target_host?: string;
  project_name?: string;
  port_number?: number;
  port_service?: string;
  cvss_score?: number;
  calculated_risk_score?: number;

  // Compatibility aliases
  target_ip?: string;
  affected_port?: number;
  affected_service?: string;
  exposure_level?: string;
  confidence_score?: number;
  source_type?: string;
}

export interface Scan {
  id: number;
  project_id: number;
  target_id: number;
  scan_type: string; // BASIC, SERVICE, IMPORTED_XML
  status: string; // Queued, Running, Completed, Failed, Cancelled
  started_at: string;
  completed_at?: string;
  duration_seconds?: number;
  raw_output?: string;
  error_message?: string;
  target_host?: string;
  target_name?: string;
  open_ports?: number;

  // Compatibility alias
  executed_at?: string;
  command?: string;
}

export interface Evidence {
  id: number;
  finding_id?: number;
  evidence_type: string;
  content: string;
  filename?: string;
  created_at: string;

  // Compatibility aliases
  project_id?: number;
  target_id?: number;
  title?: string;
  content_type?: string;
  data?: string;
  file_reference?: string;
}

export interface ActivityLog {
  id: number;
  project_id: number;
  event_type: string;
  description: string;
  created_at: string;
}

export interface ProjectDashboardData {
  project_id: number;
  project_name: string;
  authorized_lab: boolean;
  total_targets: number;
  total_scans: number;
  successful_scans: number;
  failed_scans: number;
  total_ports: number;
  open_ports: number;
  total_findings: number;
  critical_findings: number;
  high_findings: number;
  medium_findings: number;
  low_findings: number;
  recent_scans: Array<{
    id: number;
    target_ip: string;
    target_name?: string;
    scan_type: string;
    status: string;
    open_ports?: number;
    duration?: string;
    executed_at: string;
  }>;
  recent_findings: Array<{
    id: number;
    title: string;
    severity: string;
    target_ip: string;
    risk_score: number;
    source: string;
    created_at: string;
  }>;
  risk_distribution: Array<{
    name: string;
    value: number;
    color: string;
  }>;
  top_exposed_services: Array<{
    service: string;
    count: number;
  }>;
  recent_activities: ActivityLog[];
}

export interface AIAnalysisResult {
  id?: number;
  finding_id: number;
  provider: string;
  model_name?: string;
  summary: string;
  why_it_matters: string;
  impact: string;
  evidence_interpretation?: string;
  recommendation: string;
  next_step: string;
  suggested_severity?: string;
  severity_reason?: string;
  confidence_assessment?: string;
  limitations?: string[];
  is_latest?: boolean;
  created_at?: string;
  is_mock?: boolean;

  // Real-World Storytelling Fields
  observed_fact?: string;
  real_world_example?: string;
  hypothetical_attack_scenario?: string;
  business_impact?: string;
  what_was_not_proven?: string;

  // Compatibility aliases
  title?: string;
  executive_explanation?: string;
  potential_impact?: string;
  recommended_remediation?: string;
  suggested_next_step?: string;
}

export interface ProjectAISummary {
  executive_summary: string;
  overall_risk_assessment: string;
  top_findings: string[];
  most_important_observations: string[];
  recommended_priorities: string[];
  limitations: string[];
}

export interface AIQuestionResponse {
  answer: string;
  supporting_findings: string[];
  limitations: string[];
}

export interface RiskBreakdown {
  finding_id: number;
  severity: string;
  severity_weight: number;
  cvss_score: number;
  cvss_component: number;
  exposure_level: string;
  exposure_weight: number;
  service_importance: number;
  confidence_score: number;
  final_risk_score: number;
  risk_level: string;
  formula_explanation: string;
}

// Stage 6 — Attack Surface & MITRE ATT&CK Types
export interface AttackSurfaceNode {
  id: string;
  label: string;
  type: 'PROJECT' | 'TARGET' | 'PORT' | 'SERVICE' | 'FINDING' | 'TECHNIQUE';
  risk: string;
  metadata: Record<string, any>;
}

export interface AttackSurfaceEdge {
  id: string;
  source: string;
  target: string;
  label?: string;
}

export interface AttackSurfaceGraph {
  nodes: AttackSurfaceNode[];
  edges: AttackSurfaceEdge[];
  metadata: {
    targets: number;
    ports: number;
    services: number;
    findings: number;
    techniques: number;
  };
}

export interface MITRETechnique {
  id: number;
  technique_id: string;
  name: string;
  tactic: string;
  description?: string;
  url?: string;
}

export interface FindingTechniqueMapping {
  id: number;
  finding_id?: number;
  finding_title?: string;
  finding_severity?: string;
  technique_id: string;
  name?: string;
  technique_name?: string;
  tactic: string;
  confidence: string;
  mapping_source: string;
  rationale?: string;
  url?: string;
}

export interface ProjectMITRESummary {
  mapped_techniques: number;
  tactics_represented: number;
  findings_with_mappings: number;
  mappings: FindingTechniqueMapping[];
}

// Stage 7 — Reports & Demo Mode Types
export interface Report {
  id: number;
  project_id: number;
  project_name?: string;
  name: string;
  format: string; // HTML, PDF, BOTH
  status: string; // Completed, Generating, Failed
  file_path?: string;
  summary?: string;
  finding_count: number;
  overall_risk: number;
  created_at: string;
  updated_at?: string;
}

export interface DemoResetResult {
  status: string;
  message: string;
  demo_projects_recreated: number;
}


