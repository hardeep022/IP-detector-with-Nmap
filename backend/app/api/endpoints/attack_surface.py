from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.database.session import get_db
from app.database import models
from app.services.ai.service import AIServiceManager

router = APIRouter()

@router.get("/projects/{project_id}/attack-surface")
@router.get("/projects/{project_id}/attack-surface/graph")
def get_attack_surface_graph(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
    target_ids = [t.id for t in targets]

    scans = db.query(models.Scan).filter(models.Scan.project_id == project_id).all()
    ports = db.query(models.Port).filter(models.Port.target_id.in_(target_ids)).all() if target_ids else []
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()

    finding_ids = [f.id for f in findings]
    finding_techs = db.query(models.FindingTechnique).filter(
        models.FindingTechnique.finding_id.in_(finding_ids)
    ).all() if finding_ids else []

    tech_ids = list(set(ft.technique_id for ft in finding_techs))
    techniques = db.query(models.MITRETechnique).filter(
        models.MITRETechnique.id.in_(tech_ids)
    ).all() if tech_ids else []

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []

    # 1. Project Node
    nodes.append({
        "id": f"proj_{proj.id}",
        "label": proj.name,
        "type": "PROJECT",
        "risk": "Informational",
        "metadata": {"description": proj.description or "Scope", "authorized_lab": proj.authorized_lab}
    })

    # 2. Target Nodes
    for t in targets:
        t_node_id = f"target_{t.id}"
        nodes.append({
            "id": t_node_id,
            "label": t.host,
            "type": "TARGET",
            "risk": "High" if t.authorized else "Medium",
            "metadata": {"target_type": t.target_type, "authorized": t.authorized, "host": t.host}
        })
        edges.append({
            "id": f"e_proj_{proj.id}_target_{t.id}",
            "source": f"proj_{proj.id}",
            "target": t_node_id,
            "label": "contains"
        })

    # 3. Port & Service Nodes
    port_node_map = {}
    for p in ports:
        p_node_id = f"port_{p.id}"
        port_node_map[p.id] = p_node_id
        t_node_id = f"target_{p.target_id}"

        nodes.append({
            "id": p_node_id,
            "label": f"{p.port}/{p.protocol}",
            "type": "PORT",
            "risk": "Medium" if p.state == "open" else "Low",
            "metadata": {"port": p.port, "protocol": p.protocol, "state": p.state, "service": p.service}
        })
        edges.append({
            "id": f"e_{t_node_id}_{p_node_id}",
            "source": t_node_id,
            "target": p_node_id,
            "label": "exposes"
        })

        # Service Node
        svc_node_id = f"svc_{p.id}"
        nodes.append({
            "id": svc_node_id,
            "label": p.service,
            "type": "SERVICE",
            "risk": "Medium",
            "metadata": {"service": p.service, "product": p.product or "N/A", "version": p.version or "N/A"}
        })
        edges.append({
            "id": f"e_{p_node_id}_{svc_node_id}",
            "source": p_node_id,
            "target": svc_node_id,
            "label": "runs"
        })

    # 4. Finding Nodes
    for f in findings:
        f_node_id = f"finding_{f.id}"
        nodes.append({
            "id": f_node_id,
            "label": f.title,
            "type": "FINDING",
            "risk": f.severity,
            "metadata": {"title": f.title, "severity": f.severity, "risk_score": f.risk_score, "rule_id": f.rule_id}
        })

        if f.port_id and f.port_id in port_node_map:
            svc_node_id = f"svc_{f.port_id}"
            edges.append({
                "id": f"e_{svc_node_id}_{f_node_id}",
                "source": svc_node_id,
                "target": f_node_id,
                "label": "vulnerable"
            })
        else:
            t_node_id = f"target_{f.target_id}"
            edges.append({
                "id": f"e_{t_node_id}_{f_node_id}",
                "source": t_node_id,
                "target": f_node_id,
                "label": "finding_on"
            })

    # 5. Technique Nodes
    tech_node_map = {}
    for tech in techniques:
        tech_node_id = f"tech_{tech.id}"
        tech_node_map[tech.id] = tech_node_id
        nodes.append({
            "id": tech_node_id,
            "label": f"{tech.technique_id}: {tech.name}",
            "type": "TECHNIQUE",
            "risk": "High",
            "metadata": {"technique_id": tech.technique_id, "name": tech.name, "tactic": tech.tactic, "url": tech.url}
        })

    for ft in finding_techs:
        f_node_id = f"finding_{ft.finding_id}"
        tech_node_id = f"tech_{ft.technique_id}"
        if tech_node_id in tech_node_map:
            edges.append({
                "id": f"e_{f_node_id}_{tech_node_id}",
                "source": f_node_id,
                "target": tech_node_id,
                "label": "maps_to"
            })

    return {
        "nodes": nodes,
        "edges": edges,
        "metadata": {
            "targets": len(targets),
            "ports": len(ports),
            "services": len(ports),
            "findings": len(findings),
            "techniques": len(techniques)
        }
    }

@router.post("/projects/{project_id}/ai-attack-surface-summary")
async def generate_ai_attack_surface_summary(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
    findings = db.query(models.Finding).filter(models.Finding.project_id == project_id).all()
    ports = db.query(models.Port).filter(models.Port.target_id.in_([t.id for t in targets])).all() if targets else []

    high_risk_count = sum(1 for f in findings if f.severity in ["Critical", "High"])
    service_names = list(set(p.service for p in ports))

    return {
        "summary": f"Attack surface analysis for '{proj.name}' identifies {len(targets)} target hosts, {len(ports)} exposed ports across {len(service_names)} network services, and {len(findings)} security findings ({high_risk_count} High/Critical).",
        "key_exposures": [
            f"Exposed administrative services: {', '.join([s for s in service_names if s in ['smb', 'rdp', 'ssh', 'microsoft-ds', 'ms-wbt-server']]) or 'None'}",
            f"Active web application endpoints: {', '.join([s for s in service_names if 'http' in s]) or 'None'}"
        ],
        "high_risk_nodes": [f.title for f in findings if f.severity in ["Critical", "High"]][:3],
        "relevant_techniques": ["T1046 (Network Service Scanning)", "T1021.002 (SMB/Admin Shares)", "T1021.001 (RDP)"],
        "recommended_priorities": [
            "Apply host firewall rules to restrict TCP/445 SMB and TCP/3389 RDP.",
            "Enforce Network Level Authentication and Multi-Factor Authentication."
        ],
        "limitations": [
            "SIMULATED / EDUCATIONAL ATTACK SURFACE SUMMARY",
            "Analysis reflects non-destructive scanner facts and rule inferences."
        ]
    }
