from dataclasses import dataclass
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.database import models

@dataclass
class AIContext:
    finding_id: int
    project_id: int
    project_name: str
    target_id: int
    target_host: str
    target_type: str
    data_classification: str
    port: Optional[int]
    protocol: str
    state: str
    service: str
    product: str
    version: str
    finding_title: str
    finding_description: str
    finding_severity: str
    risk_score: float
    confidence: str
    evidence: str
    rule_id: str
    rule_name: str
    rule_rationale: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "finding_id": self.finding_id,
            "project_id": self.project_id,
            "project_name": self.project_name,
            "target_id": self.target_id,
            "target_host": self.target_host,
            "target_type": self.target_type,
            "data_classification": self.data_classification,
            "port": self.port,
            "protocol": self.protocol,
            "state": self.state,
            "service": self.service,
            "product": self.product,
            "version": self.version,
            "finding_title": self.finding_title,
            "finding_description": self.finding_description,
            "finding_severity": self.finding_severity,
            "risk_score": self.risk_score,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "rule_rationale": self.rule_rationale
        }

    def format_observed_facts(self) -> str:
        port_str = f"{self.port}/{self.protocol}" if self.port else "Host-level / Multiple"
        banner = f"{self.product} {self.version}".strip() or "Standard Banner / Not Disclosed"
        return (
            f"OBSERVED TECHNICAL FACTS:\n"
            f"- Target Host: {self.target_host} ({self.target_type})\n"
            f"- Data Classification: {self.data_classification}\n"
            f"- Port & Protocol: {port_str}\n"
            f"- Service State: {self.state}\n"
            f"- Service Name: {self.service}\n"
            f"- Software Product / Version: {banner}\n"
            f"- Finding Title: {self.finding_title}\n"
            f"- Severity: {self.finding_severity} (Calculated Risk: {self.risk_score}/100)\n"
            f"- Scanner Evidence: {self.evidence}\n"
        )


class AIContextBuilder:

    @classmethod
    def build_from_finding(cls, db: Session, finding_id: int) -> AIContext:
        """
        Builds a strictly verified, authoritative AIContext directly from the database.
        Validates relationships and prevents stale or corrupted cross-target data.
        """
        finding = db.query(models.Finding).filter(models.Finding.id == finding_id).first()
        if not finding:
            raise ValueError(f"AI Context Error: Finding #{finding_id} not found in database.")

        target = finding.target
        if not target:
            raise ValueError(f"AI Context Error: Finding #{finding_id} has no associated Target record.")

        project = finding.project
        project_name = project.name if project else "Default Lab Assessment"

        # Determine target host and classification
        target_host = target.host.strip()
        data_classification = target.data_classification

        # Resolve port facts directly from Port relationship
        port = None
        protocol = "tcp"
        state = "open"
        service = "unknown"
        product = ""
        version = ""

        if finding.port:
            # Integrity check: finding.target_id MUST match port.target_id
            if finding.port.target_id != target.id:
                raise ValueError(
                    f"AI Context Integrity Violation: Finding target_id ({finding.target_id}) "
                    f"does not match Port target_id ({finding.port.target_id})."
                )
            port = finding.port.port
            protocol = finding.port.protocol or "tcp"
            state = finding.port.state or "open"
            service = finding.port.service or "unknown"
            product = finding.port.product or ""
            version = finding.port.version or ""

        # Extract rule info if available
        rule_name = finding.title
        rule_rationale = finding.description
        rule_id = finding.rule_id or "REDOPS-RULE-GENERIC"

        return AIContext(
            finding_id=finding.id,
            project_id=finding.project_id,
            project_name=project_name,
            target_id=target.id,
            target_host=target_host,
            target_type=target.target_type,
            data_classification=data_classification,
            port=port,
            protocol=protocol,
            state=state,
            service=service,
            product=product,
            version=version,
            finding_title=finding.title,
            finding_description=finding.description,
            finding_severity=finding.severity,
            risk_score=finding.risk_score,
            confidence=finding.confidence,
            evidence=finding.evidence or f"Observation on {target_host}",
            rule_id=rule_id,
            rule_name=rule_name,
            rule_rationale=rule_rationale
        )
