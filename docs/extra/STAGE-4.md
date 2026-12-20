# Stage 4 Documentation — Vulnerability & Risk Analysis Engine

RedOps AI has been upgraded to a Stage 4 architecture featuring a deterministic, rule-based vulnerability evaluation engine, duplicate finding prevention using cryptographic fingerprinting, transparent risk scoring, and a Stage 5 AI preparation layer.

---

## 🛠️ 1. Finding Engine Architecture & Data Flow

Reconnaissance results (open ports, protocols, services, product banners, and versions) are evaluated against modular rule definitions in `backend/app/rules/`.

```
[Completed Recon Scan / XML Import]
                 |
                 v
   [POST /api/scans/{scan_id}/analyze]
                 |
                 v
   [FindingEngine.evaluate_scan()]
                 |
  +--------------+--------------+
  |                             |
  v                             v
[Per-Port Rule Check]     [Host-Level Rule Check]
  |                             |
  +--------------+--------------+
                 |
                 v
   [Generate Deterministic Fingerprint]
   fingerprint = sha256(target_id:port_id:rule_id)
                 |
     +-----------+-----------+
     |                       |
(Exists in DB?)        (New Finding?)
     |                       |
  (Update Evidence)    (Compute Risk via RiskEngine)
     |                       |
     +-----------+-----------+
                 |
                 v
   [Persist & Return Findings]
```

---

## 🛡️ 2. Duplicate Prevention & Fingerprinting

To prevent repeated scans from generating identical duplicate vulnerability records, every rule finding generates a deterministic hash:

$$\text{Fingerprint} = \text{SHA256}(\text{target\_id} : \text{port\_id} : \text{rule\_id})[:32]$$

- If a finding with an identical fingerprint exists: the system updates the `evidence` artifact and `updated_at` timestamp without creating a new database row.
- If no matching fingerprint is found: a new `Finding` record is created.

---

## 📡 3. REST API Specification

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Analysis** | POST | `/api/scans/{scan_id}/analyze` | Evaluate scan results against rules & generate findings |
| | POST | `/api/findings/{id}/recalculate-risk` | Recompute finding risk score |
| | GET | `/api/projects/{project_id}/risk-summary` | Aggregated risk metrics for project |
| **Rules** | GET | `/api/findings/rules` | List all loaded detection rules |
| | GET | `/api/findings/rules/{rule_id}` | Get specific rule definition |
| **Findings**| GET | `/api/projects/{project_id}/findings` | Filtered & sorted findings register |
| | GET | `/api/findings/{id}` | Get detailed finding view & rule metadata |
| | POST | `/api/projects/{project_id}/findings` | Manual finding creation |
| | PUT | `/api/findings/{id}` | Update status or details |
| | DELETE | `/api/findings/{id}` | Delete finding |

---

## 🧪 4. Testing & Verification

Automated test suite `tests/test_stage4_risk_and_rules.py`:

```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```

### Verified Test Cases
- Rule loader loading (`test_rule_loader`)
- Risk score calculation formula (`test_risk_engine_calculation`)
- Finding generation & duplicate prevention (`test_finding_generation_and_duplicate_prevention`)
- Empty scan rule evaluation (`test_empty_scan_analysis`)
