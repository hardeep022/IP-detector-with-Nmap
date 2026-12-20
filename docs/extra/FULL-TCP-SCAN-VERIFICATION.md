# RedOps AI Full TCP (1–65535) Port Scanning Verification Report

**Date:** 2026-08-17  
**Target Tested:** `192.168.31.181` (Authorized Lab Host: Kali Linux VM)  
**Status:** ALL TESTS PASSED

---

## 1. Overview of New Scan Profiles

RedOps AI has been upgraded to support full TCP port scanning (ports 1–65535) for explicitly authorized lab targets without removing the existing fast demonstration profiles.

| Profile Name | Scan Scope | Execution Mechanism | Target Use Case |
| :--- | :--- | :--- | :--- |
| **QUICK** | Top 100 fast ports (`-F`) | `["nmap", "-oX", "-", "-Pn", "-sT", "-F", "-T4", target]` | Fast classroom / demo walkthroughs |
| **FULL_TCP** | All 65,535 TCP ports (`-p-`) | `["nmap", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", target]` | Complete port enumeration |
| **FULL_TCP_SERVICE** | All 65,535 TCP ports + Service detection | **Two-Stage Workflow:**<br>1. `["nmap", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", target]`<br>2. Service probe on discovered open ports: `["nmap", "-oX", "-", "-Pn", "-sT", "-sV", "-p", "<open_ports>", "-T4", target]` | Comprehensive lab port & banner assessment |
| **ADVANCED_UDP** | UDP Scanning | Disabled in UI (Lab feature — Disabled) | Future roadmap safeguard |

---

## 2. Live Scan Commands & Execution Verification

### 2.1 Profile: `FULL_TCP` (Scan #11)

- **Command Executed:**
  ```
  ["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", "192.168.31.181"]
  ```
- **Number of TCP Ports Scanned:** `65535` (`services="1-65535"`)
- **Number of Open Ports Discovered:** `1` (Port `22`)
- **Number of Closed Ports:** `65534` (`extraports state="closed" count="65534"`)
- **Scan Duration:** `5.67 seconds`
- **Raw XML Evidence:**
  ```xml
  <scaninfo type="connect" protocol="tcp" numservices="65535" services="1-65535"/>
  <host starttime="1786906150" endtime="1786906156">
    <status state="up" reason="user-set" reason_ttl="0"/>
    <address addr="192.168.31.181" addrtype="ipv4"/>
    <hostnames><hostname name="kali.lan" type="PTR"/></hostnames>
    <ports>
      <extraports state="closed" count="65534">
        <extrareasons reason="conn-refused" count="65534" proto="tcp" ports="1-21,23-65535"/>
      </extraports>
      <port protocol="tcp" portid="22">
        <state state="open" reason="syn-ack" reason_ttl="0"/>
        <service name="ssh" method="table" conf="3"/>
      </port>
    </ports>
  </host>
  ```

---

### 2.2 Profile: `FULL_TCP_SERVICE` (Scan #12 — Two-Stage Execution)

- **Stage 1 (Port Discovery):**
  - Command: `["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", "192.168.31.181"]`
  - Ports Scanned: `1–65535`
  - Discovered Open Ports: `[22]`
- **Stage 2 (Targeted Service & Version Probe):**
  - Command: `["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-Pn", "-sT", "-sV", "-p", "22", "-T4", "192.168.31.181"]`
  - Service Identified: `ssh`
  - Product & Version Identified: `OpenSSH 10.3p1 Debian 5 (protocol 2.0)`
- **Total Two-Stage Duration:** `5.31 seconds`
- **Raw XML Evidence:**
  ```xml
  <scaninfo type="connect" protocol="tcp" numservices="1" services="22"/>
  <host starttime="1786906172" endtime="1786906172">
    <status state="up" reason="user-set" reason_ttl="0"/>
    <address addr="192.168.31.181" addrtype="ipv4"/>
    <hostnames><hostname name="kali.lan" type="PTR"/></hostnames>
    <ports>
      <port protocol="tcp" portid="22">
        <state state="open" reason="syn-ack" reason_ttl="0"/>
        <service name="ssh" product="OpenSSH" version="10.3p1 Debian 5" extrainfo="protocol 2.0" ostype="Linux" method="probed" conf="10">
          <cpe>cpe:/a:openbsd:openssh:10.3p1</cpe>
          <cpe>cpe:/o:linux:linux_kernel</cpe>
        </service>
      </port>
    </ports>
  </host>
  ```

---

### 2.3 Profile: `QUICK` (Scan #13 — Regression Verification)

- **Command Executed:**
  ```
  ["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-Pn", "-sT", "-F", "-T4", "192.168.31.181"]
  ```
- **Number of Ports Scanned:** `100` (Fast top 100 ports via `-F`)
- **Discovered Open Ports:** `22`
- **Duration:** `< 1 second`

---

## 3. Database Records (`redops.db`)

### `scans` table
| id | target_id | scan_type | status | duration_seconds | open_ports |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **11** | 2 | **FULL_TCP** | Completed | 5 | 1 |
| **12** | 2 | **FULL_TCP_SERVICE** | Completed | 5 | 1 |
| **13** | 2 | **QUICK** | Completed | 0 | 1 |

### `ports` table
| id | scan_id | target_id | port | protocol | state | service | product | version |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 9 | 11 | 2 | 22 | tcp | open | ssh | | |
| 10 | 12 | 2 | 22 | tcp | open | ssh | OpenSSH | 10.3p1 Debian 5 |
| 11 | 13 | 2 | 22 | tcp | open | ssh | | |

---

## 4. API Endpoints Verification

### `GET /api/scans/12`
```json
{
  "id": 12,
  "project_id": 1,
  "target_id": 2,
  "scan_type": "FULL_TCP_SERVICE",
  "status": "Completed",
  "started_at": "2026-08-16T18:49:27.362690",
  "completed_at": "2026-08-16T18:49:32.675980",
  "duration_seconds": 5,
  "target_host": "192.168.31.181",
  "open_ports": 1,
  "discovered_port_count": 1,
  "scan_profile": "FULL_TCP_SERVICE",
  "scan_duration": 5
}
```

### `GET /api/scans/12/ports`
```json
[
  {
    "id": 10,
    "scan_id": 12,
    "target_id": 2,
    "port": 22,
    "protocol": "tcp",
    "state": "open",
    "service": "ssh",
    "product": "OpenSSH",
    "version": "10.3p1 Debian 5",
    "created_at": "2026-08-16T18:49:32.690198",
    "service_name": "ssh"
  }
]
```

---

## 5. UI Updates in `ReconPage.tsx`

1. **Recon Profile Selector Dropdown:**
   - `Quick (Fast Demonstration Scan)`
   - `Full TCP (Ports 1–65535)`
   - `Full TCP + Service Detection (Two-Stage)`
   - `Advanced UDP (Lab feature — Disabled)`
   - `Imported Nmap XML File`
2. **Dynamic Warning Banner:**
   - Displayed when selecting `FULL_TCP` or `FULL_TCP_SERVICE`:
     `⚠️ Full TCP scans may take longer than Quick scans.`
3. **Two-Stage Workflow Indicator:**
   - Displayed when selecting `FULL_TCP_SERVICE`:
     - `• Stage 1: Full TCP discovery (Ports 1–65535)`
     - `• Stage 2: Service/version detection on discovered open ports`
4. **Discovered Services Table:**
   - Displays row `:22` | `tcp` | `open` | `ssh` | `OpenSSH` | `10.3p1 Debian 5`.

---

## 6. Finding & Report Generation

- **Rule Analysis on Full TCP Scan (`POST /api/findings/scan/12/analyze`):**
  - Finding #4: *Exposed Remote Administration Interface* (SSH on 22/tcp, High Severity, Risk Score: 79.5, MITRE T1021.004)
  - Finding #5: *Service Version Information Disclosure* (SSH OpenSSH 10.3p1 Debian 5 banner exposure, Low Severity, Risk Score: 59.5)
- **Executive Assessment Report Generation (`POST /api/reports/projects/1/reports`):**
  - Generated Report #2: *Lab Assessment Full TCP Scan Report* (`status: "Completed"`).

---

## 7. Pass / Fail Evaluation

| Check | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- |
| **Command contains `-p-`** | `-p-` present in Full TCP commands | Present in Stage 1 and Full TCP | **PASS** |
| **Does not use `-F`** | `-F` omitted from Full TCP profiles | Omitted | **PASS** |
| **TCP Ports Scanned** | 65,535 ports scanned | `services="1-65535"` | **PASS** |
| **Port 22 Discovered** | 22/tcp open | Open port 22 enumerated | **PASS** |
| **Service Detection** | OpenSSH version resolved | `OpenSSH 10.3p1 Debian 5` | **PASS** |
| **XML Output Valid** | Valid XML returned | Well-formed XML parsed | **PASS** |
| **Database Storage** | Scans and ports persisted | Records in `scans` and `ports` | **PASS** |
| **API Endpoints** | Scans and ports returned | Clean JSON returned | **PASS** |
| **UI Profile & Warning** | Warning and stages visible | UI updated & built | **PASS** |
| **Finding Generation** | Real findings generated | 2 findings generated | **PASS** |
| **Report Generation** | Reports reflect scan facts | Report generated | **PASS** |
| **Automated Tests** | All unit tests pass | 38 passed | **PASS** |

**Final Result: PASS**
