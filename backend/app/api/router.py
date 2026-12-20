from fastapi import APIRouter
from app.api.endpoints import (
    projects, targets, scans, findings, ai, evidence, reports, stats, attack_surface, mitre, demo
)

api_router = APIRouter()

# Projects & Dashboard
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])

# Targets
api_router.include_router(targets.router, prefix="/targets", tags=["Targets"])

# Scans & Ports
api_router.include_router(scans.router, prefix="/scans", tags=["Scans & Ports"])

# Findings & Risk
api_router.include_router(findings.router, prefix="/findings", tags=["Findings"])

# AI Security Analyst
api_router.include_router(ai.router, prefix="/ai", tags=["AI Security Analyst"])

# Evidence Locker
api_router.include_router(evidence.router, prefix="/evidence", tags=["Evidence"])

# Executive Reports
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])

# Attack Surface & Topology
api_router.include_router(attack_surface.router, tags=["Attack Surface"])

# MITRE ATT&CK Framework
api_router.include_router(mitre.router, tags=["MITRE ATT&CK"])

# Demo Reset
api_router.include_router(demo.router, prefix="/demo", tags=["Demo Mode"])

# System Stats
api_router.include_router(stats.router, prefix="/stats", tags=["System Telemetry"])
