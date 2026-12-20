import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.database import models
from app.rules import RuleRegistry
from app.services.risk_engine import RiskEngine

class FindingEngine:

    @staticmethod
    def generate_fingerprint(host: Any, port: Any, rule_id: str) -> str:
        """
        Deduplication fingerprint based strictly on host + port + rule_id.
        Accepts hostname/IP string (or target_id), port number int/Port object, and rule_id.
        """
        host_str = str(host).strip().lower()
        if hasattr(port, "port"):
            port_num = port.port
        else:
            try:
                port_num = int(port or 0)
            except (ValueError, TypeError):
                port_num = 0
        raw = f"{host_str}:{port_num}:{rule_id}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]

    @classmethod
    def create_finding_mitre_mappings(cls, db: Session, finding: models.Finding, rule_id: str):
        rule = RuleRegistry.get_rule(rule_id)
        if not rule or not rule.mitre_techniques:
            return

        for mt in rule.mitre_techniques:
            tech_id = mt["technique_id"]
            rationale = mt["rationale"]

            db_tech = db.query(models.MITRETechnique).filter(models.MITRETechnique.technique_id == tech_id).first()
            if db_tech:
                existing_map = db.query(models.FindingTechnique).filter(
                    models.FindingTechnique.finding_id == finding.id,
                    models.FindingTechnique.technique_id == db_tech.id
                ).first()

                if not existing_map:
                    new_map = models.FindingTechnique(
                        finding_id=finding.id,
                        technique_id=db_tech.id,
                        mapping_source="rule",
                        confidence=finding.confidence,
                        rationale=rationale
                    )
                    db.add(new_map)
        db.commit()

    @classmethod
    def evaluate_scan(cls, db: Session, scan_id: int) -> List[models.Finding]:
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        if not scan:
            return []

        target = scan.target
        if not target:
            return []

        ports = db.query(models.Port).filter(models.Port.scan_id == scan_id, models.Port.state == "open").all()
        rules = RuleRegistry.get_all_rules()
        generated_findings: List[models.Finding] = []

        # 1. Evaluate Port-level Rules
        for port in ports:
            port_dict = {
                "port": port.port,
                "protocol": port.protocol,
                "state": port.state,
                "service": port.service,
                "product": port.product or "",
                "version": port.version or ""
            }

            for rule in rules:
                if not rule.enabled:
                    continue

                try:
                    if rule.condition_func(port_dict):
                        fp = cls.generate_fingerprint(target.host, port.port, rule.rule_id)
                        
                        existing = db.query(models.Finding).filter(models.Finding.fingerprint == fp).first()
                        if not existing:
                            # Fallback check by target_id, rule_id, and matching port number
                            candidate_findings = db.query(models.Finding).filter(
                                models.Finding.target_id == target.id,
                                models.Finding.rule_id == rule.rule_id
                            ).all()
                            for cf in candidate_findings:
                                if cf.port and cf.port.port == port.port:
                                    existing = cf
                                    existing.fingerprint = fp
                                    break

                        if existing:
                            existing.port_id = port.id
                            existing.evidence = f"Updated via scan #{scan_id} ({scan.scan_type}): Port {port.port}/{port.protocol} ({port.service} {port.product or ''} {port.version or ''})"
                            existing.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
                            db.commit()
                            cls.create_finding_mitre_mappings(db, existing, rule.rule_id)
                            generated_findings.append(existing)
                        else:
                            risk_calc = RiskEngine.calculate_risk_score(
                                severity=rule.severity,
                                cvss_score=7.0,
                                exposure_level="High" if target.authorized else "Medium",
                                service_name=port.service,
                                confidence_score=rule.confidence
                            )

                            new_finding = models.Finding(
                                project_id=scan.project_id,
                                target_id=target.id,
                                port_id=port.id,
                                rule_id=rule.rule_id,
                                fingerprint=fp,
                                title=rule.name,
                                description=rule.description,
                                severity=rule.severity,
                                risk_score=risk_calc["final_risk_score"],
                                confidence=rule.confidence,
                                evidence=f"Scanner fact: Port {port.port}/{port.protocol} ({port.service}) state '{port.state}'",
                                impact=f"Exposing {port.service} on {target.host} expands attack surface area.",
                                recommendation=rule.recommendation,
                                source="rule_engine",
                                status="open"
                            )
                            db.add(new_finding)
                            db.commit()
                            db.refresh(new_finding)
                            cls.create_finding_mitre_mappings(db, new_finding, rule.rule_id)
                            generated_findings.append(new_finding)
                except Exception:
                    pass

        # 2. Evaluate Host-level Rules (e.g. Surface size)
        host_dict = {
            "open_ports_count": len(ports),
            "target_host": target.host
        }

        for rule in rules:
            if not rule.enabled:
                continue

            try:
                if rule.condition_func(host_dict):
                    fp = cls.generate_fingerprint(target.host, 0, rule.rule_id)
                    existing = db.query(models.Finding).filter(models.Finding.fingerprint == fp).first()
                    if not existing:
                        existing = db.query(models.Finding).filter(
                            models.Finding.target_id == target.id,
                            models.Finding.rule_id == rule.rule_id,
                            models.Finding.port_id.is_(None)
                        ).first()
                        if existing:
                            existing.fingerprint = fp

                    if existing:
                        existing.evidence = f"Updated via scan #{scan_id}: {len(ports)} open ports enumerated."
                        existing.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
                        db.commit()
                        cls.create_finding_mitre_mappings(db, existing, rule.rule_id)
                        generated_findings.append(existing)
                    else:
                        risk_calc = RiskEngine.calculate_risk_score(
                            severity=rule.severity,
                            cvss_score=6.0,
                            exposure_level="High" if target.authorized else "Medium",
                            service_name="Multiple",
                            confidence_score=rule.confidence
                        )

                        new_finding = models.Finding(
                            project_id=scan.project_id,
                            target_id=target.id,
                            port_id=None,
                            rule_id=rule.rule_id,
                            fingerprint=fp,
                            title=rule.name,
                            description=rule.description,
                            severity=rule.severity,
                            risk_score=risk_calc["final_risk_score"],
                            confidence=rule.confidence,
                            evidence=f"Enumeration observation: {len(ports)} open ports active on target host {target.host}.",
                            impact="Expanded surface area allows potential targeted service probing.",
                            recommendation=rule.recommendation,
                            source="rule_engine",
                            status="open"
                        )
                        db.add(new_finding)
                        db.commit()
                        db.refresh(new_finding)
                        cls.create_finding_mitre_mappings(db, new_finding, rule.rule_id)
                        generated_findings.append(new_finding)
            except Exception:
                pass

        return generated_findings
