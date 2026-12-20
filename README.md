# RedOps AI

## AI-Assisted Penetration Testing & Attack-Surface Analysis Platform

**Developed by Hardeep Singh — 2026**

> From Reconnaissance to Risk — Powered by AI.

**RedOps AI** is an AI-assisted attack-surface analysis, threat posture modeling, and laboratory reconnaissance platform designed strictly for authorized educational security labs, cybersecurity classes, and intentionally vulnerable sandbox environments.

```
Authorized Lab Target Scope
             ↓
Reconnaissance (Nmap / XML Import)
             ↓
Finding Correlation (Rule Engine)
             ↓
Risk Prioritization (1-100 Score)
             ↓
AI Security Analyst Interpretation
             ↓
Attack Surface Graph (Cytoscape.js)
             ↓
MITRE ATT&CK Mapping
             ↓
Professional HTML & PDF Report
```

> [!IMPORTANT]
> **SAFETY & SCOPE DECLARATION**
> RedOps AI is built exclusively for authorized testing environments. It does **not** implement malware, exploit payloads, credential theft, brute force, persistence, evasion, or arbitrary scanning. All live scanning functionality enforces an explicit target authorization check (`authorized == True`).

---

## 🎓 8-Minute College Viva Demo Script

Follow this exact click-by-click sequence for a flawless 8-minute demonstration:

```
[1. Dashboard] ➔ [2. Targets] ➔ [3. Reconnaissance] ➔ [4. Findings] ➔ [5. AI Analyst] ➔ [6. Reports]
```

### Step 1: Dashboard (`/`) — (0:00 – 1:15)
- **Action:** Open `http://localhost:5173/`
- **Talking Points:**
  - Introduce **RedOps AI**: an educational attack-surface analysis platform that translates raw scanner output into business risk and remediation using AI.
  - Highlight the single authorized scope badge: **`AUTHORIZED LAB`**.
  - Show the 4 KPI cards: 1 Authorized Target, 3 Findings, Priority Issues, and Scans.
  - Point out the 5-step Assessment Workflow stepper.

### Step 2: Targets (`/targets`) — (1:15 – 2:15)
- **Action:** Click **Targets** on the sidebar or stepper.
- **Talking Points:**
  - Show the single authorized lab target: **`scanme.nmap.org`** (or configured local lab IP).
  - Emphasize security safety: Scanning is strictly locked down to explicitly authorized assets—no scanning of unauthorized third-party sites.

### Step 3: Reconnaissance (`/recon`) — (2:15 – 3:45)
- **Action:** Click **Reconnaissance**.
- **Talking Points:**
  - Select target `scanme.nmap.org` and choose **QUICK** or **SERVICE** profile.
  - Explain safe subprocess execution (`shell=False`, strict argument validation, timeout limits).
  - **Demo Reliability Tip:** If offline or on restricted Wi-Fi, click **Import Nmap XML** and paste content from `sample-data/sample_nmap.xml` for an instant, guaranteed demo.

### Step 4: Security Findings (`/findings`) — (3:45 – 5:15)
- **Action:** Click **Findings**.
- **Talking Points:**
  - Explain the rule engine correlation: open ports automatically map to vulnerabilities with **zero duplicates** (fingerprinted by `host + port + rule_id`).
  - Highlight the visible **Transparent Risk Prioritization Formula** banner:
    $$\text{Risk Score} = [(40\%\text{ Sev}) + (25\%\text{ CVSS}) + (20\%\text{ Service}) + (15\%\text{ Confidence})] \times \text{Exposure}$$
  - Click any **[Score/100]** button to display the interactive score breakdown modal.

### Step 5: AI Security Analyst (`/ai-analyst`) — (5:15 – 6:45)
- **Action:** Click **AI Analyst**.
- **Talking Points:**
  - Select a finding (e.g. *HTTP Service Exposed*) and click **ANALYZE WITH AI**.
  - Works 100% offline via the deterministic `MockAIProvider` (or OpenAI when key is set).
  - Highlight AI Safety features:
    1. **"Human verification required"** banner.
    2. **"What We Actually Observed"** (Observed fact) vs. Interpretation.
    3. **"What Was NOT Proven"** (Factuality guarantee).
    4. Structured **Scanner Evidence** card with clean wrapping.

### Step 6: Executive Reports (`/reports`) — (6:45 – 8:00)
- **Action:** Click **Reports**.
- **Talking Points:**
  - Note that the reports list starts clean for this assessment.
  - Click **[Generate New Report]**, enter a title (e.g. *College Cybersecurity Lab Final Assessment*), and click **Create**.
  - Click the report preview icon to view the generated executive report and show PDF download capabilities.
  - Conclude the viva demonstration.

---

## ⚡ Core Platform Capabilities

- **Stage 1 — Core Architecture**: React 18, Vite, Tailwind CSS, FastAPI, SQLite/SQLAlchemy, Cytoscape attack surface visualizer, HTML executive report generator, and Security Analyst Mock AI engine.
- **Stage 2 — Database & Dashboard**: SQLAlchemy ORM schema (`Project`, `Target`, `Scan`, `Port`, `Finding`, `Evidence`, `AIAnalysis`, `ActivityLog`), TopBar scope selector, 5 KPI stat cards, 4 visual charts, event audit stream, and simulated lab data labeling (`SIMULATED LAB DATA`).
- **Stage 3 — Nmap Reconnaissance Module**: Safe Nmap subprocess execution engine (`shell=False`, fixed profile argument arrays, 120s timeout), safe XML parser (< 10MB limit), Nmap XML import, scan history timeline, and target reconnaissance summaries.
- **Stage 4 — Vulnerability & Risk Analysis Engine**: Modular rule loader (`REDOPS-ADMIN-001`, `REDOPS-WEB-001`, `REDOPS-INFO-001`, `REDOPS-SURFACE-001`), deterministic fingerprinting for 0 duplicate findings, transparent risk scoring (1-100), visual risk breakdown UI component, multi-filtering & sorting toolbar, and AI preparation layer.
- **Stage 5 — AI Security Analyst Module**: Provider abstraction layer (`MockAIProvider`, `OpenAIProvider`), Pydantic structured output validation, context sanitization, XML delimiter prompt injection defense (`<UNTRUSTED_SCANNER_EVIDENCE>`), analysis history preservation & regeneration, human severity review controls, project executive summaries, interactive Q&A interface, and rate limiting.
- **Stage 6 — Attack Surface Visualization & MITRE ATT&CK Mapping**: Cytoscape.js graph visualizer with accessible node shapes (Hexagon, Ellipse, Diamond, Round-Rectangle, Octagon, Star), curated educational MITRE ATT&CK dataset (`T1046`, `T1021.002`, `T1021.001`, `T1021.004`, `T1110`, `T1082`, `T1190`), automatic rule-to-technique propagation, Potential Risk Path view mode, Presentation Mode canvas, `/mitre` framework register, and AI attack surface posture summaries.
- **Stage 7 — Professional Report Generator & Presentation Mode**: Report Center (`/reports`), Report Preview (`/reports/:id`), 16-section HTML standalone & PDF printable report generator (`ReportLab`), automated secret credential filtering (`mask_secrets`), 12-slide Presentation Mode (`/presentation`), and developer Demo Reset API (`POST /api/demo/reset`).

---

## 🚀 Quickstart Guide

### One-Command Unified Startup (Starts Backend & Frontend Together)
```powershell
npm run dev
```
- **Frontend Dashboard:** `http://localhost:5173/`
- **Backend API & Swagger Docs:** `http://127.0.0.1:8000/docs`
- **Presentation Mode:** `http://localhost:5173/presentation`

---

### Individual Service Commands
- **Backend Only:** `npm run dev:backend` (or `python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload`)
- **Frontend Only:** `npm run dev:frontend` (or `cd frontend && npm run dev`)

### 3. Automated Test Suite
```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```

---

## 📚 Documentation Resources

- [`docs/STAGE-7.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-7.md) — Stage 7 Professional Report Generator & Presentation Mode
- [`docs/REPORT-GENERATION.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/REPORT-GENERATION.md) — Stage 7 Report Generation & Secret Filtering Guide
- [`docs/PRESENTATION-MODE.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/PRESENTATION-MODE.md) — Stage 7 Presentation Mode & Demo Dataset Guide
- [`docs/STAGE-6.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-6.md) — Stage 6 Attack Surface & MITRE ATT&CK System
- [`docs/STAGE-5.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-5.md) — Stage 5 AI Security Analyst Module
- [`docs/STAGE-4.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-4.md) — Stage 4 Finding Engine & Rules Catalog
- [`docs/STAGE-3.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-3.md) — Stage 3 Nmap Engine & XML Import Pipeline
- [`docs/STAGE-2.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-2.md) — Stage 2 Database & Dashboard Architecture
- [`docs/STAGE-1.md`](file:///c:/Users/Amandeep%20Singh/Desktop/redops-ai/docs/STAGE-1.md) — Stage 1 Initial System Architecture
