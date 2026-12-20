# RedOps AI Implementation Plan

RedOps AI is an AI-assisted penetration-testing and attack-surface analysis platform designed specifically for authorized security lab environments and cybersecurity educational demonstrations.

## Architectural Architecture

- **Frontend**: React + TypeScript + Vite + Tailwind CSS + Lucide Icons + Recharts + Cytoscape.js
- **Backend**: FastAPI (Python 3.12) + Pydantic v2 + SQLAlchemy 2.0 (SQLite / Postgres ready)
- **Scanning Integration**: Nmap XML import & live Nmap scan execution with explicit target lab authorization check
- **AI Security Analyst**: Dual-mode engine (Live API integration via environment variable + deterministic Security Analyst Mock Engine for 100% offline demos)
- **Reporting**: Dynamic HTML/Printable Executive Security Assessment Report generator

## Safety & Scope Guarantees

1. **Lab Scope Authorization**: All scan requests mandate target validation and confirmation of lab environment status (`lab_environment_confirmed=True`). No arbitrary internet subnet scanning.
2. **No Payload / Exploit Logic**: Strictly provides asset discovery, vulnerability correlation, threat modeling, AI remediation guidance, and presentation reports.
3. **Data Authenticity**: Scanner findings, raw facts, AI insights, and demo data are clearly labeled and segregated.

## Phase Walkthrough

1. **Database Schema & Models**: Setup SQLAlchemy models for `Project`, `Target`, `Scan`, `Service`, `Finding`, and `Evidence`.
2. **Core Services**:
   - Risk scoring calculation engine based on Severity, CVSS, Exposure, Service Criticality, and Confidence.
   - Nmap XML parser service to extract hosts, state, services, ports, scripts, and OS info.
   - AI Security Analyst provider layer (Live API vs. Offline Mock).
   - HTML Executive Report builder.
   - Sample lab environment seed data service.
3. **REST API Endpoints**: Full CRUD endpoints for projects, targets, scans, findings, evidence, risk, AI analysis, and reports.
4. **React Frontend**: SOC-inspired dark mode UI with interactive graphs, charts, modals, and presentation mode.
5. **Testing & Verification**: Unit tests for parser, risk engine, and API routes.
