# Stage 7 Documentation — Professional Report Generator & Presentation Mode

RedOps AI has been upgraded to a Stage 7 architecture featuring a dual HTML/PDF Executive Report Generator, a dedicated Report Center (`/reports`), Report Previewer (`/reports/:id`), secret filtering, a 12-slide Presentation Mode (`/presentation`), and a developer Demo Reset mechanism.

---

## 🛠️ 1. Architecture & Core Workflow

The end-to-end RedOps AI 8-stage workflow:

$$\text{Authorized Lab} \longrightarrow \text{Reconnaissance} \longrightarrow \text{Findings} \longrightarrow \text{Risk Analysis} \longrightarrow \text{AI Analysis} \longrightarrow \text{Attack Surface} \longrightarrow \text{MITRE Mapping} \longrightarrow \text{Professional Report}$$

---

## 📄 2. Report Generation Service (`ReportService`)

The report engine synthesizes data from 8 entities:
`PROJECT`, `TARGET`, `SCAN`, `PORT`, `FINDING`, `EVIDENCE`, `AI_ANALYSIS`, and `MITRE_TECHNIQUE`.

### 16 Executive Report Sections
1. **Cover Page**: Title, assessment name, date, scope, environment badge ("AUTHORIZED SECURITY LAB"), simulated label ("SIMULATED LAB DATA" if applicable). No fake company names.
2. **Executive Summary**: Scope metrics, service counts, finding metrics, risk score + optional AI summary badge (`AI-GENERATED SUMMARY`).
3. **Assessment Scope**: Explicit scope statement: *"Testing was performed only against targets explicitly designated as authorized security-lab targets."*
4. **Methodology**: 10-phase cybersecurity methodology + explicit guarantee: *"The platform does not automatically exploit targets."*
5. **Target Overview**: Host, type, authorization, ports count, findings count, risk score.
6. **Attack Surface Summary**: Topology metrics & risk path overview.
7. **Reconnaissance Results**: Scanner history & discovered service details labeled scanner-derived.
8. **Security Findings**: Complete finding cards with severity, risk breakdown, evidence, impact, recommendation.
9. **Finding Risk Score**: Composite formula explanation + mandatory disclaimer: *"This is an internal RedOps AI prioritization score and is not an official CVSS score."*
10. **MITRE ATT&CK Mapping**: Technique mappings with explicit wording *"Relevant ATT&CK Technique"* & non-exploitation disclaimer.
11. **AI-Assisted Analysis**: AI insight cards labeled `AI-GENERATED ANALYSIS` & disclaimer *"AI-generated content requires human verification."*
12. **Evidence & Logs**: Raw scan evidence with automatic secret masking (filters passwords, API keys, bearer tokens).
13. **Recommendations**: Grouped into Immediate, High Priority, Medium Priority, and Long Term.
14. **Prioritized Remediation Plan**: Sorted table by risk score descending.
15. **Limitations**: Mandatory list of 7 assessment boundaries.
16. **Conclusion**: Posture summary & continuous monitoring guidance.

---

## 📺 3. Presentation Mode (`/presentation`)

Designed for college classroom demonstrations. Features a 12-slide full-screen presentation interface:
* **Slide 1**: REDOPS AI Cover & Authorized Lab Badge
* **Slide 2**: The Problem (Raw Output Complexity)
* **Slide 3**: The Solution (RedOps AI Workflow)
* **Slide 4**: Authorized Lab Target Scope
* **Slide 5**: Reconnaissance Results
* **Slide 6**: Security Findings Distribution
* **Slide 7**: Composite Risk Scoring Engine
* **Slide 8**: Interactive Attack Surface Graph Topology
* **Slide 9**: MITRE ATT&CK Framework Mapping
* **Slide 10**: AI Security Analyst Interactive Demo (`[Analyze Finding]`)
* **Slide 11**: Professional Report Generator Structure
* **Slide 12**: Core Pillars Summary

### Keybindings:
* `ArrowRight` / `Space`: Next slide
* `ArrowLeft`: Previous slide
* `Escape`: Exit presentation mode

---

## 📡 4. REST API Specification

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Reports** | GET | `/api/reports/projects/{project_id}/reports` | List project reports |
| | POST | `/api/reports/projects/{project_id}/reports` | Generate new HTML/PDF report |
| | GET | `/api/reports/reports/{report_id}` | Get report metadata |
| | GET | `/api/reports/reports/{report_id}/html` | Get standalone HTML report |
| | GET | `/api/reports/reports/{report_id}/pdf` | Get printable PDF report |
| | DELETE | `/api/reports/reports/{report_id}` | Delete report record |
| **Demo Reset** | POST | `/api/demo/reset` | Reset "College Cybersecurity Lab" demo dataset |

---

## 🧪 5. Testing & Verification

```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```
Passed all 26 automated unit & integration tests (`test_stage7_reports_and_presentation.py`).
