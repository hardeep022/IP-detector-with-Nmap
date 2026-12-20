from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database.session import Base

def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    authorized_lab = Column(Boolean, default=True, nullable=False)
    status = Column(String(50), default="Active", nullable=False) # Active, Completed, Archived
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    targets = relationship("Target", back_populates="project", cascade="all, delete-orphan")
    scans = relationship("Scan", back_populates="project", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="project", cascade="all, delete-orphan")
    activities = relationship("ActivityLog", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="project", cascade="all, delete-orphan")

    @property
    def authorized_target_desc(self):
        return "Authorized Lab Environment Scope"

    @property
    def is_lab_environment(self):
        return self.authorized_lab


class Target(Base):
    __tablename__ = "targets"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    host = Column(String(100), nullable=False, index=True)
    target_type = Column(String(50), default="Server", nullable=False) # Server, Workstation, Router, Database
    description = Column(Text, nullable=True)
    authorized = Column(Boolean, default=True, nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    project = relationship("Project", back_populates="targets")
    scans = relationship("Scan", back_populates="target", cascade="all, delete-orphan")
    ports = relationship("Port", back_populates="target", cascade="all, delete-orphan")
    services = relationship("Port", back_populates="target", overlaps="ports", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="target", cascade="all, delete-orphan")

    @property
    def ip_address(self):
        return self.host

    @property
    def hostname(self):
        return self.host

    @property
    def is_authorized(self):
        return self.authorized

    @property
    def data_classification(self):
        host_str = self.host.strip() if self.host else ""
        notes_str = (self.notes or "").upper()
        desc_str = (self.description or "").upper()
        if (
            host_str.startswith("203.0.113.")
            or host_str.startswith("198.51.100.")
            or host_str.startswith("192.0.2.")
            or "SIMULATED" in notes_str
            or "SIMULATED" in desc_str
            or "DEMO" in notes_str
        ):
            return "SIMULATED_DEMO"
        return "LIVE_AUTHORIZED"


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    target_id = Column(Integer, ForeignKey("targets.id"), nullable=False, index=True)
    scan_type = Column(String(50), nullable=False) # BASIC, SERVICE, IMPORTED_XML
    status = Column(String(50), default="Queued", nullable=False, index=True) # Queued, Running, Completed, Failed, Cancelled
    started_at = Column(DateTime, default=utc_now, nullable=False)
    completed_at = Column(DateTime, default=utc_now, nullable=True)
    duration_seconds = Column(Integer, default=0, nullable=False)
    raw_output = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)

    project = relationship("Project", back_populates="scans")
    target = relationship("Target", back_populates="scans")
    ports = relationship("Port", back_populates="scan", cascade="all, delete-orphan")
    services = relationship("Port", back_populates="scan", overlaps="ports", cascade="all, delete-orphan")

    @property
    def executed_at(self):
        return self.started_at

    @property
    def command(self):
        return f"{self.scan_type} against {self.target.host if self.target else 'Target'}"

    @property
    def open_ports(self):
        return len([p for p in self.ports if p.state == "open"]) if self.ports else 0

    @property
    def discovered_port_count(self):
        return len(self.ports) if self.ports else 0

    @property
    def scan_profile(self):
        return self.scan_type

    @property
    def scan_duration(self):
        return self.duration_seconds


class Port(Base):
    __tablename__ = "ports"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=True, index=True)
    target_id = Column(Integer, ForeignKey("targets.id"), nullable=False, index=True)
    port = Column(Integer, nullable=False, index=True)
    protocol = Column(String(20), default="tcp", nullable=False)
    state = Column(String(50), default="open", nullable=False) # open, closed, filtered
    service = Column(String(100), nullable=False, default="unknown")
    product = Column(String(150), nullable=True)
    version = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    scan = relationship("Scan", back_populates="ports")
    target = relationship("Target", back_populates="ports")
    findings = relationship("Finding", back_populates="port")

    @property
    def service_name(self):
        return self.service

Service = Port


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    target_id = Column(Integer, ForeignKey("targets.id"), nullable=False, index=True)
    port_id = Column(Integer, ForeignKey("ports.id"), nullable=True, index=True)
    rule_id = Column(String(100), nullable=True, index=True)
    fingerprint = Column(String(100), nullable=True, index=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, index=True) # Critical, High, Medium, Low, Informational
    risk_score = Column(Float, default=0.0, nullable=False, index=True)
    confidence = Column(String(20), default="High", nullable=False) # High, Medium, Low
    evidence = Column(Text, nullable=True)
    impact = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)
    source = Column(String(50), default="rule_engine", nullable=False, index=True) # scanner, rule_engine, manual, ai, simulated
    status = Column(String(50), default="open", nullable=False, index=True) # open, investigating, confirmed, false_positive, resolved
    
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    project = relationship("Project", back_populates="findings")
    target = relationship("Target", back_populates="findings")
    port = relationship("Port", back_populates="findings")
    service = relationship("Port", back_populates="findings", overlaps="port")
    evidences = relationship("Evidence", back_populates="finding", cascade="all, delete-orphan")
    ai_analyses = relationship("AIAnalysis", back_populates="finding", cascade="all, delete-orphan")
    finding_techniques = relationship("FindingTechnique", back_populates="finding", cascade="all, delete-orphan")

    @property
    def cvss_score(self):
        return round(self.risk_score / 10.0, 1)

    @property
    def calculated_risk_score(self):
        return self.risk_score

    @property
    def affected_port(self):
        return self.port.port if self.port else None

    @property
    def affected_service(self):
        return self.port.service if self.port else None

    @property
    def source_type(self):
        return self.source


class Evidence(Base):
    __tablename__ = "evidences"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=True, index=True)
    evidence_type = Column(String(50), default="text", nullable=False) # text, scan_log, screenshot_ref
    content = Column(Text, nullable=False)
    filename = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    finding = relationship("Finding", back_populates="evidences")

    @property
    def title(self):
        return self.filename or f"Evidence #{self.id}"

    @property
    def data(self):
        return self.content

    @property
    def content_type(self):
        return self.evidence_type

    @property
    def file_reference(self):
        return self.filename


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=False, index=True)
    provider = Column(String(50), default="mock", nullable=False) # mock, openai, openrouter
    model_name = Column(String(100), default="gpt-4o-mini", nullable=False)
    summary = Column(Text, nullable=False)
    why_it_matters = Column(Text, nullable=False)
    impact = Column(Text, nullable=False)
    evidence_interpretation = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=False)
    next_step = Column(Text, nullable=False)
    suggested_severity = Column(String(50), nullable=True)
    severity_reason = Column(Text, nullable=True)
    confidence_assessment = Column(String(50), default="High", nullable=True)
    limitations = Column(Text, nullable=True) # JSON list or string
    is_latest = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    # Real-World Storytelling & Factuality Fields
    observed_fact = Column(Text, nullable=True)
    real_world_example = Column(Text, nullable=True)
    hypothetical_attack_scenario = Column(Text, nullable=True)
    business_impact = Column(Text, nullable=True)
    what_was_not_proven = Column(Text, nullable=True)

    finding = relationship("Finding", back_populates="ai_analyses")


class MITRETechnique(Base):
    __tablename__ = "mitre_techniques"

    id = Column(Integer, primary_key=True, index=True)
    technique_id = Column(String(50), unique=True, nullable=False, index=True) # e.g. T1046, T1021.002
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    tactic = Column(String(100), nullable=False, index=True) # Reconnaissance, Lateral Movement, etc.
    url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    finding_techniques = relationship("FindingTechnique", back_populates="technique", cascade="all, delete-orphan")


class FindingTechnique(Base):
    __tablename__ = "finding_techniques"

    id = Column(Integer, primary_key=True, index=True)
    finding_id = Column(Integer, ForeignKey("findings.id"), nullable=False, index=True)
    technique_id = Column(Integer, ForeignKey("mitre_techniques.id"), nullable=False, index=True)
    mapping_source = Column(String(50), default="rule", nullable=False) # rule, manual, ai, simulated
    confidence = Column(String(20), default="High", nullable=False) # High, Medium, Low
    rationale = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    finding = relationship("Finding", back_populates="finding_techniques")
    technique = relationship("MITRETechnique", back_populates="finding_techniques")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False) # target_added, scan_imported, service_discovered, finding_created, ai_analyzed
    description = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)

    project = relationship("Project", back_populates="activities")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    format = Column(String(50), default="BOTH", nullable=False) # HTML, PDF, BOTH
    status = Column(String(50), default="Completed", nullable=False) # Completed, Generating, Failed
    file_path = Column(String(500), nullable=True)
    summary = Column(Text, nullable=True)
    finding_count = Column(Integer, default=0, nullable=False)
    overall_risk = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    project = relationship("Project", back_populates="reports")


# Compound Indexes for Frequent Queries
Index("idx_target_project_auth", Target.project_id, Target.authorized)
Index("idx_finding_project_sev_status", Finding.project_id, Finding.severity, Finding.status)
Index("idx_port_target_state", Port.target_id, Port.state)
Index("idx_scan_project_target", Scan.project_id, Scan.target_id)
Index("idx_finding_fingerprint", Finding.fingerprint)
Index("idx_ai_analysis_finding", AIAnalysis.finding_id, AIAnalysis.is_latest)
Index("idx_finding_technique_pair", FindingTechnique.finding_id, FindingTechnique.technique_id)
Index("idx_report_project_status", Report.project_id, Report.status)
