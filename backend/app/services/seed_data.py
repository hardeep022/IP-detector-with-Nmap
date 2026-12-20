import os
import json
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.database import models
from app.core.config import settings
from app.services.finding_engine import FindingEngine
from app.services.risk_engine import RiskEngine

INITIAL_MITRE_TECHNIQUES = [
    {
        "technique_id": "T1046",
        "name": "Network Service Scanning",
        "tactic": "Reconnaissance",
        "description": "Adversaries may attempt to get a listing of services running on remote hosts to identify target vulnerabilities.",
        "url": "https://attack.mitre.org/techniques/T1046/"
    },
    {
        "technique_id": "T1021.002",
        "name": "SMB/Windows Admin Shares",
        "tactic": "Lateral Movement",
        "description": "Adversaries may use SMB to interact with administrative network shares to transfer files and execute remote commands.",
        "url": "https://attack.mitre.org/techniques/T1021/002/"
    },
    {
        "technique_id": "T1021.001",
        "name": "Remote Desktop Protocol",
        "tactic": "Lateral Movement",
        "description": "Adversaries may connect to a remote system using RDP to interact with desktop applications and administration tools.",
        "url": "https://attack.mitre.org/techniques/T1021/001/"
    },
    {
        "technique_id": "T1021.004",
        "name": "SSH",
        "tactic": "Lateral Movement",
        "description": "Adversaries may use SSH connections to log into remote Linux or network systems for administrative access.",
        "url": "https://attack.mitre.org/techniques/T1021/004/"
    },
    {
        "technique_id": "T1110",
        "name": "Brute Force",
        "tactic": "Credential Access",
        "description": "Adversaries may use brute force password guessing against exposed administrative services to gain access.",
        "url": "https://attack.mitre.org/techniques/T1110/"
    },
    {
        "technique_id": "T1082",
        "name": "System Information Discovery",
        "tactic": "Discovery",
        "description": "Adversaries may attempt to get detailed information about the operating system, banner names, or software version.",
        "url": "https://attack.mitre.org/techniques/T1082/"
    },
    {
        "technique_id": "T1190",
        "name": "Exploit Public-Facing Application",
        "tactic": "Initial Access",
        "description": "Adversaries may attempt to exploit vulnerabilities in internet/network facing applications e.g. web servers.",
        "url": "https://attack.mitre.org/techniques/T1190/"
    }
]

def seed_initial_data(db: Session):
    # 1. Seed MITRE ATT&CK Techniques
    tech_map = {}
    for mt in INITIAL_MITRE_TECHNIQUES:
        t_obj = db.query(models.MITRETechnique).filter(models.MITRETechnique.technique_id == mt["technique_id"]).first()
        if not t_obj:
            t_obj = models.MITRETechnique(
                technique_id=mt["technique_id"],
                name=mt["name"],
                tactic=mt["tactic"],
                description=mt["description"],
                url=mt["url"]
            )
            db.add(t_obj)
            db.commit()
            db.refresh(t_obj)
        tech_map[t_obj.technique_id] = t_obj

    # 2. Seed Single Project: "College Cybersecurity Lab"
    project = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    if not project:
        project = models.Project(
            name="College Cybersecurity Lab",
            description="Authorized educational laboratory environment for security assessment, attack-surface analysis, and AI interpretation.",
            authorized_lab=True,
            status="Active"
        )
        db.add(project)
        db.commit()
        db.refresh(project)

    # 3. Seed Single Authorized Target (scanme.nmap.org or configured via DEFAULT_TARGET_HOST)
    target_host = (os.getenv("DEFAULT_TARGET_HOST") or getattr(settings, "DEFAULT_TARGET_HOST", "scanme.nmap.org")).strip()
    target_desc = f"Authorized Target ({target_host}) — Educational security lab testing scope."
    target_notes = f"Authorized target {target_host} for lab reconnaissance."

    t_web = db.query(models.Target).filter(models.Target.project_id == project.id, models.Target.host == target_host).first()
    if not t_web:
        t_web = models.Target(
            project_id=project.id,
            host=target_host,
            target_type="Server",
            description=target_desc,
            authorized=True,
            notes=target_notes
        )
        db.add(t_web)
        db.commit()
        db.refresh(t_web)

    # 4. Seed Baseline Scan
    scan_web = db.query(models.Scan).filter(models.Scan.target_id == t_web.id).first()
    if not scan_web:
        scan_raw = f"Nmap scan report for {target_host}\nPORT 80/tcp OPEN http Apache httpd 2.4.52 (Ubuntu)\nPORT 443/tcp OPEN https Apache SSL / OpenSSL 3.0.2\nPORT 22/tcp OPEN ssh OpenSSH 8.9p1 Ubuntu"
        scan_web = models.Scan(
            project_id=project.id,
            target_id=t_web.id,
            scan_type="SERVICE",
            status="Completed",
            duration_seconds=5,
            raw_output=scan_raw
        )
        db.add(scan_web)
        db.commit()
        db.refresh(scan_web)

    # 5. Seed Ports
    ports_data = [
        (t_web.id, scan_web.id, 80, "tcp", "open", "http", "Apache httpd", "2.4.52"),
        (t_web.id, scan_web.id, 443, "tcp", "open", "https", "Apache SSL", "TLS 1.3"),
        (t_web.id, scan_web.id, 22, "tcp", "open", "ssh", "OpenSSH", "8.9p1")
    ]
    port_objs = []
    for tid, sid, p_num, p_proto, p_state, p_svc, p_prod, p_ver in ports_data:
        pt = db.query(models.Port).filter(models.Port.target_id == tid, models.Port.port == p_num).first()
        if not pt:
            pt = models.Port(
                scan_id=sid,
                target_id=tid,
                port=p_num,
                protocol=p_proto,
                state=p_state,
                service=p_svc,
                product=p_prod,
                version=p_ver
            )
            db.add(pt)
            db.commit()
            db.refresh(pt)
        port_objs.append(pt)

    # 6. Seed Findings
    findings_data = [
        {
            "target_id": t_web.id,
            "port_id": port_objs[0].id,
            "port_num": 80,
            "rule_id": "REDOPS-WEB-001",
            "title": "HTTP Service Exposed",
            "severity": "Medium",
            "description": "Cleartext HTTP web service exposed on TCP/80.",
            "evidence": f"Scan fact: Port 80/tcp open (service: http, product: Apache httpd 2.4.52) on {target_host}.",
            "impact": "Unencrypted HTTP traffic allows interception of cleartext request headers and credentials.",
            "recommendation": "Redirect all port 80 HTTP traffic to HTTPS (port 443) and enforce HTTP Strict Transport Security (HSTS).",
            "source": "rule_engine",
            "tech_ids": ["T1190", "T1082"]
        },
        {
            "target_id": t_web.id,
            "port_id": port_objs[1].id,
            "port_num": 443,
            "rule_id": "REDOPS-SURFACE-001",
            "title": "HTTPS Service Detected",
            "severity": "Low",
            "description": "Encrypted HTTPS web service active on TCP/443.",
            "evidence": f"Scan fact: Port 443/tcp open (service: https, product: Apache SSL TLS 1.3) on {target_host}.",
            "impact": "Demonstrates baseline encrypted TLS transport layer configuration in assessment workflow.",
            "recommendation": "Maintain modern cipher suites (TLS 1.3/1.2) and schedule automated certificate renewal checks.",
            "source": "rule_engine",
            "tech_ids": ["T1082"]
        },
        {
            "target_id": t_web.id,
            "port_id": port_objs[2].id,
            "port_num": 22,
            "rule_id": "REDOPS-ADMIN-001",
            "title": "SSH Service Exposed",
            "severity": "Medium",
            "description": "Remote SSH administrative gateway exposed on TCP/22.",
            "evidence": f"Scan fact: Port 22/tcp open (service: ssh, product: OpenSSH 8.9p1) on {target_host}.",
            "impact": "Direct exposure of SSH management service enables potential brute-force guessing and service fingerprinting.",
            "recommendation": "Enforce SSH public-key authentication only, disable root login, and restrict access via bastion host or VPN.",
            "source": "rule_engine",
            "tech_ids": ["T1021.004", "T1110"]
        }
    ]

    for fd in findings_data:
        fp = FindingEngine.generate_fingerprint(t_web.host, fd["port_num"], fd["rule_id"])
        existing = db.query(models.Finding).filter(models.Finding.fingerprint == fp).first()
        if not existing:
            risk_calc = RiskEngine.calculate_risk_score(
                severity=fd["severity"],
                cvss_score=8.5 if fd["severity"] == "Critical" else (7.0 if fd["severity"] == "High" else (5.0 if fd["severity"] == "Medium" else 2.5)),
                exposure_level="High" if fd["severity"] in ["Critical", "High"] else "Medium",
                service_name="smb" if "SMB" in fd["title"] else ("http" if "HTTP" in fd["title"] else ("ssh" if "SSH" in fd["title"] else "service"))
            )
            f_obj = models.Finding(
                project_id=project.id,
                target_id=fd["target_id"],
                port_id=fd["port_id"],
                rule_id=fd["rule_id"],
                fingerprint=fp,
                title=fd["title"],
                description=fd["description"],
                severity=fd["severity"],
                risk_score=risk_calc["final_risk_score"],
                confidence="High",
                evidence=fd["evidence"],
                impact=fd["impact"],
                recommendation=fd["recommendation"],
                source=fd["source"],
                status="open"
            )
            db.add(f_obj)
            db.commit()
            db.refresh(f_obj)

            # Add AI Analysis
            ai_summary = f"Automated AI insight for {f_obj.title}."
            ai_why = "Exposed management services significantly elevate the attack surface of the lab environment."
            ai_next = "Verify remediation controls and review service exposure."
            ai_limits = ["AI-generated analysis requires human verification.", "Assessment strictly confined to authorized educational scope."]

            ai_obj = models.AIAnalysis(
                finding_id=f_obj.id,
                provider="mock",
                model_name="deterministic-mock-v1",
                summary=ai_summary,
                why_it_matters=ai_why,
                impact=f_obj.impact,
                recommendation=f_obj.recommendation,
                next_step=ai_next,
                limitations=json.dumps(ai_limits),
                is_latest=True
            )
            db.add(ai_obj)

            # Add Evidence
            ev_obj = models.Evidence(
                finding_id=f_obj.id,
                evidence_type="scan_log",
                content=f"Port {fd['port_num']} Observation: {fd['evidence']}",
                filename=f"nmap_fact_finding_{f_obj.id}.log"
            )
            db.add(ev_obj)

            # Add MITRE Mappings
            for t_id in fd["tech_ids"]:
                if t_id in tech_map:
                    db_map = models.FindingTechnique(
                        finding_id=f_obj.id,
                        technique_id=tech_map[t_id].id,
                        mapping_source="rule",
                        confidence="High",
                        rationale=f"Relevant ATT&CK Technique — Finding '{f_obj.title}' is associated with {tech_map[t_id].name}."
                    )
                    db.add(db_map)
            db.commit()

    # Note: No old reports seeded. Reports table starts empty for fresh viva demonstration.


def reset_demo_data(db: Session) -> Dict[str, Any]:
    """
    Safely reset only the demo project dataset ("College Cybersecurity Lab") while leaving user projects intact.
    """
    demo_projects = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").all()
    deleted_count = len(demo_projects)

    for dp in demo_projects:
        db.delete(dp)
    db.commit()

    # Re-seed the fresh demo dataset
    seed_initial_data(db)

    return {
        "status": "success",
        "message": "Demo data reset successfully.",
        "demo_projects_recreated": deleted_count or 1
    }


seed_lab_environment = seed_initial_data
