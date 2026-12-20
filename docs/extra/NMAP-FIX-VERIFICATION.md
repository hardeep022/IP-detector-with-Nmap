# RedOps AI Live Nmap Fix Verification Report

**Date:** 2026-08-17  
**Target:** `192.168.31.181` (Authorized Lab Host: Kali Linux VM)  
**Status:** ALL TESTS PASSED  

---

## 1. Original Command & Original Failure

### Original Commands
- **BASIC:** `["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-F", "-T4", "192.168.31.181"]`
- **SERVICE:** `["C:\Program Files (x86)\Nmap\nmap.EXE", "-oX", "-", "-sV", "-F", "-T4", "192.168.31.181"]`

### Original Failure
Nmap executed ICMP/ARP host discovery probes by default. On Windows (without `-Pn` and without `-sT`), the ping probes failed against the lab VM. Nmap reported:
```xml
<runstats>
  <finished summary="Nmap done at Mon Aug 17 00:06:50 2026; 1 IP address (0 hosts up) scanned in 1.75 seconds" elapsed="1.75" exit="success"/>
  <hosts up="0" down="1" total="1"/>
</runstats>
```
As a result, Nmap skipped port scanning completely. `parse_nmap_xml` returned `[]`, no ports were inserted into SQLite, `GET /api/scans/{id}/ports` returned `[]`, and the UI displayed *"No open ports enumerated in this scan."*

---

## 2. Root Cause
The fixed argument array lacked:
1. **`-Pn`**: To disable ping-based host discovery and treat the target as active.
2. **`-sT`**: To perform standard TCP connect scans compatible with Windows unprivileged / virtual network interfaces.

---

## 3. Fixed Commands

Updated in [`backend/app/services/nmap_service.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/services/nmap_service.py):

```python
# Fixed arguments lists per scan profile - NO shell=True, NO string concatenation!
if scan_profile.upper() == "BASIC":
    cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-F", "-T4", target_host]
elif scan_profile.upper() == "SERVICE":
    cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-sV", "-F", "-T4", target_host]
else:
    cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-F", "-T4", target_host]
```

---

## 4. Live Verification Against Real Target `192.168.31.181`

### 4.1 Raw Nmap XML Output (Scan #9 - SERVICE)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE nmaprun>
<?xml-stylesheet href="file:///C:/Program Files (x86)/Nmap/nmap.xsl" type="text/xsl"?>
<!-- Nmap 7.991 scan initiated Mon Aug 17 00:14:46 2026 as: "C:\Program Files (x86)\Nmap\nmap.EXE" -oX - -Pn -sT -sV -F -T4 192.168.31.181 -->
<nmaprun scanner="nmap" args="&quot;C:\\Program Files (x86)\\Nmap\\nmap.EXE&quot; -oX - -Pn -sT -sV -F -T4 192.168.31.181" start="1786905886" startstr="Mon Aug 17 00:14:46 2026" version="7.991" xmloutputversion="1.05">
<scaninfo type="connect" protocol="tcp" numservices="100" .../>
<verbose level="0"/>
<debugging level="0"/>
<host starttime="1786905886" endtime="1786905886">
  <status state="up" reason="user-set" reason_ttl="0"/>
  <address addr="192.168.31.181" addrtype="ipv4"/>
  <hostnames>
    <hostname name="kali.lan" type="PTR"/>
  </hostnames>
  <ports>
    <extraports state="closed" count="99">
      <extrareasons reason="conn-refused" count="99" proto="tcp" .../>
    </extraports>
    <port protocol="tcp" portid="22">
      <state state="open" reason="syn-ack" reason_ttl="0"/>
      <service name="ssh" product="OpenSSH" version="10.3p1 Debian 5" extrainfo="protocol 2.0" ostype="Linux" method="probed" conf="10">
        <cpe>cpe:/a:openbsd:openssh:10.3p1</cpe>
        <cpe>cpe:/o:linux:linux_kernel</cpe>
      </service>
    </port>
  </ports>
  <times srtt="2220" rttvar="964" to="100000"/>
</host>
<runstats>
  <finished time="1786905886" timestr="Mon Aug 17 00:14:46 2026" summary="Nmap done at Mon Aug 17 00:14:46 2026; 1 IP address (1 host up) scanned in 0.27 seconds" elapsed="0.27" exit="success"/>
  <hosts up="1" down="0" total="1"/>
</runstats>
</nmaprun>
```

### 4.2 Parsed Ports (Parser Output)
```json
[
  {
    "port": 22,
    "protocol": "tcp",
    "service_name": "ssh",
    "product": "OpenSSH",
    "version": "10.3p1 Debian 5",
    "state": "open"
  }
]
```

### 4.3 Database Records (`redops.db`)

**`scans` table:**
| id | target_id | scan_type | status | duration_seconds | started_at |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 9 | 2 | SERVICE | Completed | 0 | 2026-08-16 18:44:46 |
| 10 | 2 | BASIC | Completed | 0 | 2026-08-16 18:45:59 |

**`ports` table:**
| id | scan_id | target_id | port | protocol | state | service | product | version |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 7 | 9 | 2 | 22 | tcp | open | ssh | OpenSSH | 10.3p1 Debian 5 |
| 8 | 10 | 2 | 22 | tcp | open | ssh | | |

### 4.4 API Result (`GET http://localhost:8000/api/scans/9/ports`)
```json
[
  {
    "id": 7,
    "scan_id": 9,
    "target_id": 2,
    "port": 22,
    "protocol": "tcp",
    "state": "open",
    "service": "ssh",
    "product": "OpenSSH",
    "version": "10.3p1 Debian 5",
    "created_at": "2026-08-16T18:44:46.742373",
    "service_name": "ssh"
  }
]
```

### 4.5 UI Display Result
In [`ReconPage.tsx`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/pages/ReconPage.tsx#L320-L330), when viewing Scan #9:
- **Port:** `:22`
- **Protocol:** `tcp`
- **State:** `open` (styled in emerald green badge)
- **Service:** `ssh` (styled in cyan font)
- **Product:** `OpenSSH`
- **Version:** `10.3p1 Debian 5`

### 4.6 Rule Finding Engine Analysis (`POST /api/findings/scan/9/analyze`)
Analysis against real scan results generated 2 findings:
1. **Finding #4:** *Exposed Remote Administration Interface*
   - Severity: `High` | CVSS: `8.0` | Risk Score: `79.5`
   - Evidence: `Scanner fact: Port 22/tcp (ssh) state 'open'`
   - MITRE ATT&CK Mapped: `T1021.004` (SSH Remote Administration)
2. **Finding #5:** *Service Version Information Disclosure*
   - Severity: `Low` | CVSS: `6.0` | Risk Score: `59.5`
   - Evidence: `Scanner fact: Port 22/tcp (ssh) state 'open'`

---

## 5. Summary Matrix

| Metric | Result |
| :--- | :--- |
| **Nmap command fixed** | **PASS** |
| **Host discovery** | **PASS** (`hosts up="1"`) |
| **Port 22 detected** | **PASS** (`22/tcp open ssh`) |
| **XML parsing** | **PASS** |
| **Database storage** | **PASS** |
| **API response** | **PASS** |
| **UI display** | **PASS** |
| **Real-data finding generation** | **PASS** |
