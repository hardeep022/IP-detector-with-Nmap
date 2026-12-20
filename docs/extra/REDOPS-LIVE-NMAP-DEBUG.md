# RedOps AI Live Nmap Reconnaissance Debugging Report

**Date:** 2026-08-17  
**Target Tested:** `192.168.31.181` (Authorized Lab VM)  
**Investigation Scope:** End-to-end trace of live scanning workflow to diagnose why open port 22 (SSH) does not appear in RedOps AI UI.

---

## 1. End-to-End Workflow Trace

```
+-------------------------------------------------------------------------------+
| 1. Frontend Request: User clicks "Start Authorized Scan" in ReconPage.tsx     |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 2. API Endpoint: POST /api/scans/project/{id}                                 |
|    Payload: {"target_id": 2, "scan_type": "SERVICE", ...}                    |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 3. Nmap Command Executed:                                                     |
|    "C:\Program Files (x86)\Nmap\nmap.EXE" -oX - -sV -F -T4 192.168.31.181     |
|    [!] Missing: -Pn (skip host ping) & -sT (TCP connect scan)                 |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 4. Raw Nmap Output:                                                           |
|    Nmap ping probe fails -> reports <hosts up="0" down="1" total="1"/>        |
|    Port scan was completely skipped by Nmap!                                  |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 5. Parser Result: NmapService.parse_nmap_xml()                                |
|    Filters for host.status == "up" -> Returns empty list: []                  |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 6. Database Records:                                                          |
|    - Scan record inserted: Scan #8, status="Completed", duration=1s           |
|    - Ports table: 0 records inserted                                          |
|    - Findings table: 0 records inserted                                       |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 7. API Response:                                                              |
|    - GET /api/scans/8 -> {"id": 8, "status": "Completed", "open_ports": 0}   |
|    - GET /api/scans/8/ports -> []                                             |
+-------------------------------------------------------------------------------+
                                      │
                                      ▼
+-------------------------------------------------------------------------------+
| 8. UI Result: ReconPage.tsx                                                   |
|    Renders "No open ports enumerated in this scan."                           |
+-------------------------------------------------------------------------------+
```

---

## 2. Detailed Stage-by-Stage Verification & Answers

### 1. What frontend button/action starts the scan?
In [`frontend/src/pages/ReconPage.tsx`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/pages/ReconPage.tsx):
- The user selects the Target and Recon Profile (`BASIC` or `SERVICE`) and clicks **"Start Authorized Scan"** (line 239).
- This opens the [`TargetLabConfirmationModal`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/components/TargetLabConfirmationModal.tsx).
- When the user confirms the lab safeguard, `handleConfirmedLiveScan()` triggers `api.startProjectScan(projectId, activeTarget.id, scanProfile)`.

### 2. What API endpoint does it call?
- Endpoint: `POST http://localhost:8000/api/scans/project/{project_id}`
- Defined in: [`backend/app/api/endpoints/scans.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/api/endpoints/scans.py#L46-L70)
- Request Body:
  ```json
  {
    "target_id": 2,
    "scan_type": "SERVICE",
    "lab_environment_confirmed": true
  }
  ```

### 3. What target/IP does the backend receive?
- Backend receives `target_id: 2` (or `3`), looks up `Target` record from database:
  - `target.host` = `"192.168.31.181"`
  - `target.authorized` = `True`

### 4. What Nmap command does the backend actually execute?
In [`backend/app/services/nmap_service.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/services/nmap_service.py#L172-L177):
- For **BASIC** profile:
  ```
  ["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-F", "-T4", "192.168.31.181"]
  ```
- For **SERVICE** profile:
  ```
  ["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-sV", "-F", "-T4", "192.168.31.181"]
  ```

### 5. Does the backend use `-Pn`?
- **NO.** Neither `-Pn` (skip host ping / treat all hosts as online) nor `-sT` (TCP connect scan) is in the argument list.

### 6. What is the exact Nmap stdout?
The exact stdout generated by the backend command against `192.168.31.181` is:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE nmaprun>
<?xml-stylesheet href="file:///C:/Program Files (x86)/Nmap/nmap.xsl" type="text/xsl"?>
<nmaprun scanner="nmap" args="&quot;C:\\Program Files (x86)\\Nmap\\nmap.EXE&quot; -oX - -sV -F -T4 192.168.31.181" start="1786905408" startstr="Mon Aug 17 00:06:48 2026" version="7.991" xmloutputversion="1.05">
<scaninfo type="syn" protocol="tcp" numservices="100" services="7,9,13,21-23,25-26,37,53,79-81,88,106,110-111,113,119,135,139,143-144,179,199,389,427,443-445,465,513-515,543-544,548,554,587,631,646,873,990,993,995,1025-1029,1110,1433,1720,1723,1755,1900,2000-2001,2049,2121,2717,3000,3128,3306,3389,3986,4899,5000,5009,5051,5060,5101,5190,5357,5432,5631,5666,5800,5900,6000-6001,6646,7070,8000,8008-8009,8080-8081,8443,8888,9100,9999-10000,32768,49152-49157"/>
<verbose level="0"/>
<debugging level="0"/>
<runstats><finished time="1786905410" timestr="Mon Aug 17 00:06:50 2026" summary="Nmap done at Mon Aug 17 00:06:50 2026; 1 IP address (0 hosts up) scanned in 1.75 seconds" elapsed="1.75" exit="success"/><hosts up="0" down="1" total="1"/>
</runstats>
</nmaprun>
```

### 7. What is the Nmap exit code?
- Exit code: `0` (`returncode = 0`, `exit="success"`). Nmap reports success even when 0 hosts are found up.

### 8. Is XML output generated?
- **Yes.** Valid Nmap XML is generated and passed via stdout. However, it contains `<hosts up="0" down="1" total="1"/>` and no `<ports>` tag.

### 9. Is XML parsed successfully?
- **Yes.** In [`NmapService.parse_nmap_xml()`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/services/nmap_service.py#L35-L48), `ET.fromstring(xml_content)` succeeds with 0 XML syntax errors.

### 10. What ports/services are extracted by the parser?
- **`[]` (Empty list).** Line 47 skips any host not marked `state="up"`:
  ```python
  if status_elem is not None and status_elem.get("state") != "up":
      continue
  ```

### 11. What records are inserted into the database?
- **`scans` table:** 1 record inserted (e.g. Scan #8, `scan_type='SERVICE'`, `status='Completed'`, `duration_seconds=1`, `raw_output` stored).
- **`ports` table:** `0` records inserted (loop over empty `parsed_hosts` executes 0 times).
- **`findings` table:** `0` records inserted.

### 12. What does `GET /api/scans/{id}` return?
```json
{
  "id": 8,
  "project_id": 1,
  "target_id": 2,
  "scan_type": "SERVICE",
  "status": "Completed",
  "started_at": "2026-08-16T18:36:48.357464",
  "completed_at": "2026-08-16T18:36:49.357464",
  "duration_seconds": 1,
  "error_message": null,
  "target_host": "192.168.31.181",
  "open_ports": 0
}
```

### 13. What does `GET /api/scans/{id}/ports` return?
```json
[]
```

### 14. What does the frontend receive?
- `api.getScan(8)` receives the Scan metadata object with `status: "Completed"`.
- `api.getScanPorts(8)` receives `[]`.

### 15. Why is the UI showing zero open ports?
- In [`frontend/src/pages/ReconPage.tsx`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/pages/ReconPage.tsx#L320-L336):
  Because `scanPorts` is `[]` (`length === 0`), the table renders:
  `"No open ports enumerated in this scan."`

---

## 3. Comparison: Manual Scan vs Backend Scan Execution

| Parameter | User's Working Manual Scan | RedOps Backend Execution |
| :--- | :--- | :--- |
| **Command** | `nmap -Pn -sT -sV -p 22 192.168.31.181` | `nmap -oX - -sV -F -T4 192.168.31.181` |
| **Host Discovery (`-Pn`)** | **Enabled (`-Pn`)** — assumes host is UP without ICMP probe | **Missing** — sends ICMP/ARP ping probe which gets blocked/dropped |
| **Scan Type (`-sT`)** | **`-sT` (TCP Connect)** — uses OS socket API, works reliably on Windows | **Default SYN scan** — raw sockets fail/filter on Windows non-admin/virtual adapters |
| **Nmap Host Status** | `<status state="up" reason="user-set"/>` | `<hosts up="0" down="1" total="1"/>` |
| **Port 22 Probed?** | **YES** (`22/tcp open ssh OpenSSH 10.3p1`) | **NO** (Skipped entirely due to failed ping) |

When tested with `-Pn -sT` against `192.168.31.181`:
```xml
<host starttime="1786905570" endtime="1786905570"><status state="up" reason="user-set" reason_ttl="0"/>
<address addr="192.168.31.181" addrtype="ipv4"/>
<hostnames><hostname name="kali.lan" type="PTR"/></hostnames>
<ports>
  <port protocol="tcp" portid="22"><state state="open" reason="syn-ack" reason_ttl="0"/><service name="ssh" product="OpenSSH" version="10.3p1 Debian 5" extrainfo="protocol 2.0" ostype="Linux" method="probed" conf="10"><cpe>cpe:/a:openbsd:openssh:10.3p1</cpe><cpe>cpe:/o:linux:linux_kernel</cpe></service></port>
</ports>
</host>
```

---

## 4. FIRST Stage Where Port 22 is Lost

The real port 22 is lost at **Stage 3 (Nmap command execution)**:
Because RedOps executes Nmap without `-Pn` and without `-sT`, Nmap's ICMP host discovery fails, Nmap decides the host is down, and Nmap never sends any TCP packets to port 22.

---

## 5. Root Cause Classification

**A. Nmap command is wrong**
