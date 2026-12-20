# Stage 3 Documentation — RedOps AI Nmap Reconnaissance Integration

RedOps AI has been upgraded to a Stage 3 architecture incorporating a safe, non-destructive Nmap reconnaissance engine and XML ingestion pipeline designed strictly for authorized laboratory environments.

---

## 🛠️ 1. Nmap Engine Architecture & Subprocess Safety

Live network reconnaissance is handled by `backend/app/services/nmap_service.py` via Python's standard `subprocess` module.

### Core Security Principles & Rules
1. **Target Authorization Verification**: Before initiating any scan, the engine verifies that `target.authorized == True`. If false, execution is blocked immediately.
2. **Strict Parameter Protection**: Command line arguments are constructed strictly from fixed internal arrays (e.g. `["nmap", "-oX", "-", "-sV", "-F", "-T4", target_host]`). Arbitrary user-supplied flags are strictly rejected.
3. **No Shell Execution**: Execution uses `shell=False` to prevent shell injection, command concatenation, or string expansion attacks.
4. **Execution Timeout Safeguard**: All subprocesses enforce a 120-second timeout (`timeout=120`).
5. **Nmap Installation Fallback**: If the `nmap` binary is absent in the host environment, live scans fail gracefully with an informative user error (*"Nmap is not installed or is not available in the backend environment."*), while XML Import and Demo Mode remain 100% operational.

---

## 🔄 2. Reconnaissance Scan Workflows

### Live Nmap Scan Profile Workflow
```
[User Clicks Start Scan]
        |
        v
[Target Authorized? (target.authorized == True)] ──(No)──> [Block Execution & Display Warning]
        | (Yes)
        v
[Validate Host String (IPv4 / Hostname Regex)] ──(Invalid)─> [Return 400 Bad Request]
        | (Valid)
        v
[Create DB Scan Record (status = "Running")]
        |
        v
[Execute Subprocess: nmap -oX - <PROFILE_FLAGS> <HOST> (shell=False, timeout=120)]
        |
        v
[Parse Output XML -> Update Scan & Insert Port Records -> Log Activity Event]
```

### Nmap XML Import Workflow
```
[User Ingests Nmap XML File or Paste]
        |
        v
[Enforce Max Size Check (< 10MB)]
        |
        v
[Safely Parse XML Structure (xml.etree.ElementTree)]
        |
        v
[Extract Address, Ports, Services, Products, Versions]
        |
        v
[Store Scan, Discovered Ports & Heuristic Lab Findings in Database]
```

---

## 📡 3. REST API Specification

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Scans** | POST | `/api/projects/{project_id}/scans` | Launch live authorized Nmap scan (`BASIC`, `SERVICE`) |
| | GET | `/api/projects/{project_id}/scans` | List scan history for project |
| | GET | `/api/scans/{scan_id}` | Get scan execution summary & duration |
| | GET | `/api/scans/{scan_id}/ports` | Get open ports discovered in scan |
| | POST | `/api/scans/import-nmap` | Ingest Nmap XML scan payload |
| **Targets** | GET | `/api/targets/{target_id}/scans` | Get scan history for specific target host |
| | GET | `/api/targets/{target_id}/ports` | Get enumerated open ports for target |

---

## 🛡️ 4. XML Parsing & Security Safeguards

- **Entity Expansion Protection**: XML payloads are parsed cleanly using standard XML ElementTree with strict memory size limits (< 10MB).
- **Execution Prevention**: Uploaded XML files are treated strictly as text data payloads. They are never executed, stored as binaries, or passed to external processes.
- **Malformed Payloads**: XML parsing failures return HTTP 400 with descriptive error details without spilling raw backend tracebacks.

---

## 🧪 5. Testing & Verification

Automated tests are located in `tests/test_stage3_nmap.py`:

```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```

### Verified Test Cases
- Target authorization check (`test_unauthorized_scan_rejection`)
- Target host input validation (`test_target_validation`)
- Command argument list & `shell=False` verification (`test_subprocess_fixed_command_and_shell_false`)
- Standard Nmap XML parsing (`test_xml_parsing_standard`)
- Malformed XML error handling (`test_xml_parsing_malformed`)
- Oversized XML rejection (`test_xml_parsing_oversized`)

---

## 💻 6. Installation & Execution Guide

### How to Install Nmap on Backend Host
- **Windows**: Download Nmap setup installer from [nmap.org](https://nmap.org/download.html) and add `C:\Program Files (x86)\Nmap` to your System `PATH`.
- **Linux (Debian/Ubuntu)**: `sudo apt update && sudo apt install -y nmap`
- **macOS**: `brew install nmap`

### How to Run an Authorized Lab Scan
1. Select your Project scope in the top bar.
2. Navigate to **Reconnaissance**.
3. Select an authorized target host (e.g. `192.168.56.10`).
4. Select profile (`Basic Port Scan` or `Service Detection`).
5. Click **Start Authorized Scan**.

### How to Import an Nmap XML File
1. Navigate to **Reconnaissance**.
2. Click **Import Nmap XML**.
3. Paste raw Nmap XML content or click **Load Sample XML**.
4. Click **Ingest & Parse XML**.
