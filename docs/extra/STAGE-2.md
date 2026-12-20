# Stage 2 Documentation — RedOps AI Database & Professional Dashboard

RedOps AI has been upgraded to a Stage 2 production-quality cybersecurity project architecture designed for academic laboratory demonstrations, threat posture modeling, and attack surface analysis.

---

## 💾 1. Database Architecture & Data Schema

The database relies on SQLite for initial development and utilizes SQLAlchemy 2.0 ORM declarative models designed for clean, one-click migration to PostgreSQL via the `DATABASE_URL` environment variable.

### Entity Relationship Diagram (ERD)

```
 +------------------+           +------------------+           +------------------+
 |     Project      | 1       * |      Target      | 1       * |       Scan       |
 |------------------+-----------+------------------+-----------+------------------|
 | PK id            |           | PK id            |           | PK id            |
 |    name          |           | FK project_id    |           | FK project_id    |
 |    description   |           |    host          |           | FK target_id     |
 |    authorized_lab|           |    target_type   |           |    scan_type     |
 |    status        |           |    description   |           |    status        |
 |    created_at    |           |    authorized    |           |    started_at    |
 |    updated_at    |           |    notes         |           |    completed_at  |
 +--------+---------+           +--------+---------+           +--------+---------+
          |                              |                              |
          | 1                            | 1                            | 1
          |                              |                              |
          v *                            v *                            v *
 +------------------+           +------------------+           +------------------+
 |   ActivityLog    |           |       Port       |           |     Finding      |
 |------------------|           |------------------+           |------------------|
 | PK id            |           | PK id            |           | PK id            |
 | FK project_id    |           | FK scan_id       |           | FK project_id    |
 |    event_type    |           | FK target_id     | 1       * | FK target_id     |
 |    description   |           |    port          |-----------+ FK port_id       |
 |    created_at    |           |    protocol      |           |    title         |
 +------------------+           |    state         |           |    severity      |
                                |    service       |           |    risk_score    |
                                |    product       |           |    confidence    |
                                |    version       |           |    source        |
                                +------------------+           |    status        |
                                                               +--------+---------+
                                                                        |
                                                                        +----------------+
                                                                        | 1              | 1
                                                                        v *              v *
                                                               +------------------+ +----+-------------+
                                                               |     Evidence     | |    AIAnalysis    |
                                                               |------------------| |------------------|
                                                               | PK id            | | PK id            |
                                                               | FK finding_id    | | FK finding_id    |
                                                               |    evidence_type | |    provider      |
                                                               |    content       | |    summary       |
                                                               |    filename      | |    why_it_matters|
                                                               +------------------+ |    recommendation|
                                                                                    +------------------+
```

### Database Performance Indexes
- Compound Index `idx_target_project_auth`: `(Target.project_id, Target.authorized)`
- Compound Index `idx_finding_project_sev_status`: `(Finding.project_id, Finding.severity, Finding.status)`
- Compound Index `idx_port_target_state`: `(Port.target_id, Port.state)`

---

## 📡 2. REST API Specification

All API routes are mounted under standard `/api/...` endpoints:

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Projects** | GET | `/api/projects` | List all security projects |
| | POST | `/api/projects` | Create a new project (`authorized_lab=True`) |
| | GET | `/api/projects/{id}` | Get project summary & risk level |
| | PUT | `/api/projects/{id}` | Update project metadata |
| | DELETE | `/api/projects/{id}` | Delete project & cascade clear data |
| | GET | `/api/projects/{project_id}/dashboard` | Return aggregated dashboard KPIs, 4 charts & activity feed |
| **Targets** | GET | `/api/projects/{project_id}/targets` | Get targets belonging to project |
| | POST | `/api/projects/{project_id}/targets` | Add target to project (mandates authorization confirmation) |
| | GET | `/api/targets/{id}` | Get target details & statistics |
| | PUT | `/api/targets/{id}` | Update target notes / authorization status |
| | DELETE | `/api/targets/{id}` | Remove target host |
| **Scans** | GET | `/api/projects/{project_id}/scans` | List project scans |
| | GET | `/api/scans/{id}` | Get scan raw logs & error status |
| **Ports** | GET | `/api/scans/{scan_id}/ports` | Get ports discovered in scan |
| | GET | `/api/targets/{target_id}/ports` | Get active open ports for target host |
| **Findings**| GET | `/api/projects/{project_id}/findings` | Filtered findings (`severity`, `status`, `source`) |
| | GET | `/api/findings/{id}` | Get finding details, evidence & AI analysis |
| | POST | `/api/projects/{project_id}/findings` | Create vulnerability finding |
| | PUT | `/api/findings/{id}` | Update status or risk score |
| | DELETE | `/api/findings/{id}` | Delete finding |

---

## 🎨 3. Dashboard Architecture & Metrics

The Dashboard provides high-level threat telemetry for SOC operators:

1. **KPI Stat Cards**:
   - **Total Targets**: Number of assessed lab hosts.
   - **Total Scans**: Total XML imports and Nmap executions.
   - **Open Services**: Total open ports enumerated across targets.
   - **Security Findings**: Total correlated vulnerabilities.
   - **Critical/High Risk**: Urgent remediation target count.

2. **Visual Charts**:
   - **Findings by Severity**: Bar Chart (Critical, High, Medium, Low).
   - **Findings Over Time**: Line Chart tracking discovery timeline.
   - **Top Exposed Services**: Horizontal Bar Chart (`SMB (445)`, `RDP (3389)`, `SSH (22)`, `HTTP (80)`).
   - **Risk Distribution Matrix**: Donut/Pie Chart.

3. **Recent Activity Feed**:
   Live event stream auditing key system events:
   - `"New target added: 192.168.56.10 (Windows Lab)"`
   - `"Scan imported: Nmap XML results ingested for 192.168.56.10"`
   - `"Service discovered: SMB on 192.168.56.10:445"`
   - `"Finding created: Exposed Network Service (Legacy SMBv1)"`
   - `"AI analysis completed for finding #1"`

---

## 🏷️ 4. Demo Mode & "SIMULATED LAB DATA" Marking

The system auto-seeds an initial project titled **"College Cybersecurity Lab"** containing simulated lab hosts (`192.168.56.10 — Windows Lab` and `192.168.56.20 — Linux Lab`).

- **Provenential Marking**: Every demo finding bears `source="SIMULATED LAB DATA"`.
- **UI Labeling**: Prominent amber badges (`SIMULATED LAB DATA`) appear on dashboard cards, findings tables, and top bars to ensure simulated data is never presented as live discoveries.

---

## 🛡️ 5. Authorization Safeguards & UX

- **Authorization Warning Banner**: If a target has `authorized=False`, scanning controls are disabled and display:
  > *"Scanning is disabled until this target is explicitly confirmed as an authorized lab target."*
- **Confirmation Checkbox**: Target creation forms enforce an explicit checkbox:
  `"I confirm that this target belongs to an authorized security testing environment."`
