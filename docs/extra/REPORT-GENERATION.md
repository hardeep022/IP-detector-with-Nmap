# RedOps AI — Report Generation Guide

RedOps AI generates executive-ready penetration testing and vulnerability assessment reports in standalone HTML and PDF formats.

---

## 🔒 Secret Filtering & Security Guarantees

All raw scan output, observed evidence, and user notes pass through an automated credential filter (`mask_secrets`) before entering the report engine:
* **Passwords / Passphrases**: `password=...`, `pwd: ...` -> `[REDACTED SECRET]`
* **API Keys & Bearer Tokens**: `Bearer ...`, `api_key=...` -> `[REDACTED SECRET]`
* **AWS Credentials**: `AKIA...` -> `[REDACTED AWS KEY]`
* **Private Keys**: `-----BEGIN PRIVATE KEY-----` -> `[REDACTED PRIVATE KEY]`

---

## 📊 Section Structure

Every generated report includes 16 standardized sections:
1. Cover Page
2. Executive Summary
3. Assessment Scope
4. Methodology
5. Target Overview
6. Attack Surface Summary
7. Reconnaissance Results
8. Security Findings
9. Risk Assessment
10. MITRE ATT&CK Mapping
11. AI-Assisted Analysis
12. Evidence & Logs
13. Recommendations
14. Prioritized Remediation Plan
15. Limitations
16. Conclusion

---

## ⚡ Generating Reports via API & UI

### In-App UI
1. Navigate to `/reports` (Report Center).
2. Select the target project scope.
3. Click **[Generate New Report]**.
4. Enter the report title and select format (`HTML`, `PDF`, or `BOTH`).
5. Preview instantly inside the app at `/reports/:id` or click **Download PDF**.

### REST API
```bash
# Generate report for project #1
POST /api/reports/projects/1/reports
Content-Type: application/json

{
  "name": "Executive Security Assessment",
  "format": "BOTH"
}

# Download PDF
GET /api/reports/reports/1/pdf

# Download HTML
GET /api/reports/reports/1/html
```
