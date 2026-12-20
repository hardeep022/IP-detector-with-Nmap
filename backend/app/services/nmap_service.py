import re
import xml.etree.ElementTree as ET
import subprocess
import shutil
import time
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.database.models import Target, Scan, Port, Finding
from app.services.risk_engine import RiskEngine
from app.services.activity_service import ActivityService

import ipaddress

# Regex for Domain and Local Hostname validation
HOSTNAME_REGEX = re.compile(
    r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$|'  # Domain hostname
    r'^[a-zA-Z0-9_-]+$'  # Local host string
)

MAX_XML_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB limit

class NmapService:

    @staticmethod
    def validate_target_host(host: str) -> bool:
        if not host or len(host.strip()) > 255:
            return False
        clean = host.strip()
        # 1. Check valid IPv4 or IPv6
        try:
            ipaddress.ip_address(clean)
            return True
        except ValueError:
            pass
        # 2. Check valid Hostname / Domain
        return bool(HOSTNAME_REGEX.match(clean))

    @staticmethod
    def is_nmap_installed() -> bool:
        return shutil.which("nmap") is not None

    @staticmethod
    def parse_nmap_xml(xml_content: str) -> List[Dict[str, Any]]:
        if not xml_content or len(xml_content.encode('utf-8')) > MAX_XML_SIZE_BYTES:
            raise ValueError("Invalid XML payload: size exceeds maximum 10MB limit.")

        results = []
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as e:
            raise ValueError(f"Malformed Nmap XML format: {str(e)}")

        for host in root.findall("host"):
            status_elem = host.find("status")
            if status_elem is not None and status_elem.get("state") != "up":
                continue

            ip_address = ""
            for addr in host.findall("address"):
                if addr.get("addrtype") in ["ipv4", "ipv6"]:
                    ip_address = addr.get("addr")
                    break

            if not ip_address:
                continue

            hostname = ""
            hostnames = host.find("hostnames")
            if hostnames is not None:
                h_elem = hostnames.find("hostname")
                if h_elem is not None:
                    hostname = h_elem.get("name", "")

            services = []
            findings = []

            ports_elem = host.find("ports")
            if ports_elem is not None:
                for port in ports_elem.findall("port"):
                    port_num = int(port.get("portid", 0))
                    protocol = port.get("protocol", "tcp")
                    
                    state_elem = port.find("state")
                    state = state_elem.get("state", "closed") if state_elem is not None else "closed"

                    service_elem = port.find("service")
                    svc_name = "unknown"
                    product = ""
                    version = ""

                    if service_elem is not None:
                        svc_name = service_elem.get("name", "unknown")
                        product = service_elem.get("product", "")
                        version = service_elem.get("version", "")

                    svc_data = {
                        "port": port_num,
                        "protocol": protocol,
                        "service_name": svc_name,
                        "product": product,
                        "version": version,
                        "state": state
                    }
                    services.append(svc_data)

                    # Automated Finding heuristics for cleartext/outdated lab services
                    banner = f"{product} {version}".strip().lower()
                    if "vsftpd 2.3.4" in banner:
                        findings.append({
                            "title": "vsftpd 2.3.4 Backdoor Command Execution",
                            "severity": "Critical",
                            "cvss_score": 9.8,
                            "affected_port": port_num,
                            "affected_service": svc_name,
                            "description": "vsftpd 2.3.4 contains a backdoor triggerable via a :) smiley face in the username string.",
                            "evidence": f"Detected Service Banner: {product} {version} on port {port_num}/{protocol}",
                            "recommendation": "Upgrade vsftpd immediately to a patched release or migrate to OpenSSH SFTP."
                        })
                    elif "apache" in banner and ("2.2" in banner or "2.0" in banner):
                        findings.append({
                            "title": "Outdated Apache HTTP Server Version",
                            "severity": "High",
                            "cvss_score": 7.5,
                            "affected_port": port_num,
                            "affected_service": svc_name,
                            "description": "The web server reports an end-of-life Apache release prone to request smuggling.",
                            "evidence": f"Server Banner: {product} {version}",
                            "recommendation": "Update Apache HTTP Server to latest stable release."
                        })
                    elif svc_name in ["telnet", "ftp"] and state == "open":
                        findings.append({
                            "title": f"Cleartext Protocol Enabled ({svc_name.upper()})",
                            "severity": "Medium",
                            "cvss_score": 5.3,
                            "affected_port": port_num,
                            "affected_service": svc_name,
                            "description": f"Service {svc_name.upper()} transmits authentication credentials without encryption.",
                            "evidence": f"Open port {port_num}/{protocol} running unencrypted service {svc_name}",
                            "recommendation": f"Disable {svc_name.upper()} and migrate to encrypted SSH/TLS."
                        })

            results.append({
                "ip_address": ip_address,
                "hostname": hostname,
                "services": services,
                "findings": findings
            })

        return results

    @classmethod
    def run_nmap_subprocess(cls, target_host: str, scan_profile: str) -> Tuple[str, int]:
        if not cls.validate_target_host(target_host):
            raise ValueError(f"Invalid target host string: '{target_host}'. Must be valid IP or hostname.")

        # Safety Safeguard: Documentation / Test-Net IPs (RFC 5737: 203.0.113.0/24, 198.51.100.0/24, 192.0.2.0/24)
        # NEVER launch real network connections or Nmap subprocess against simulated demo targets.
        clean_host = target_host.strip()
        if clean_host.startswith("203.0.113.") or clean_host.startswith("198.51.100.") or clean_host.startswith("192.0.2."):
            simulated_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<nmaprun scanner="nmap" args="nmap -sV -F {clean_host} (SIMULATED DEMO DATA)">
<host>
    <status state="up" reason="user-simulated"/>
    <address addr="{clean_host}" addrtype="ipv4"/>
    <hostnames><hostname name="demo-web-server.test-net"/></hostnames>
    <ports>
        <port protocol="tcp" portid="80"><state state="open"/><service name="http" product="Apache httpd" version="2.4.52"/></port>
        <port protocol="tcp" portid="443"><state state="open"/><service name="https" product="Apache SSL" version="TLS 1.3"/></port>
        <port protocol="tcp" portid="22"><state state="open"/><service name="ssh" product="OpenSSH" version="8.9p1"/></port>
    </ports>
</host>
</nmaprun>"""
            return simulated_xml, 1

        nmap_bin = shutil.which("nmap")
        if not nmap_bin:
            raise RuntimeError("Nmap executable not found in system PATH. For offline demonstration, use the 'Import Nmap XML' feature to load scan results.")

        normalized_profile = scan_profile.upper().replace(" ", "_").replace("+", "")

        # Fixed arguments lists per scan profile - NO shell=True, NO string concatenation!
        if normalized_profile in ["QUICK", "BASIC"]:
            cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-F", "-T4", target_host]
        elif normalized_profile in ["SERVICE"]:
            cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-sV", "-F", "-T4", target_host]
        elif normalized_profile in ["FULL_TCP", "FULLTCP"]:
            cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-p-", "-T4", target_host]
        elif normalized_profile in ["FULL_TCP_SERVICE", "FULLTCP_SERVICE", "FULL_TCP_SERVICE_DETECTION"]:
            # Stage 1: Full TCP Port Discovery (1-65535)
            start_t = time.time()
            stage1_cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-p-", "-T4", target_host]
            try:
                stage1_res = subprocess.run(
                    stage1_cmd,
                    shell=False,
                    capture_output=True,
                    text=True,
                    timeout=300,
                    check=True
                )
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"Full TCP scan (Stage 1) timed out after 300 seconds against target {target_host}.")
            except subprocess.CalledProcessError as e:
                err_msg = e.stderr or e.stdout or "Nmap execution returned non-zero exit code in Stage 1."
                raise RuntimeError(f"Nmap Stage 1 error: {err_msg.strip()}")

            stage1_xml = stage1_res.stdout
            stage1_parsed = cls.parse_nmap_xml(stage1_xml)
            open_ports = [
                svc["port"]
                for h in stage1_parsed
                for svc in h.get("services", [])
                if svc.get("state") == "open" and isinstance(svc.get("port"), int)
            ]

            if not open_ports:
                # No open ports found in Stage 1 — return Stage 1 discovery result
                duration = int(time.time() - start_t)
                return stage1_xml, duration

            # Stage 2: Service/Version Detection on discovered open ports ONLY
            ports_arg = ",".join(str(p) for p in sorted(set(open_ports)))
            stage2_cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-sV", "-p", ports_arg, "-T4", target_host]
            try:
                stage2_res = subprocess.run(
                    stage2_cmd,
                    shell=False,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    check=True
                )
                duration = int(time.time() - start_t)
                return stage2_res.stdout, duration
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"Nmap Service detection (Stage 2) timed out against target {target_host}.")
            except subprocess.CalledProcessError as e:
                err_msg = e.stderr or e.stdout or "Nmap execution returned non-zero exit code in Stage 2."
                raise RuntimeError(f"Nmap Stage 2 error: {err_msg.strip()}")
        else:
            cmd = [nmap_bin, "-oX", "-", "-Pn", "-sT", "-F", "-T4", target_host]

        start_t = time.time()
        try:
            res = subprocess.run(
                cmd,
                shell=False,
                capture_output=True,
                text=True,
                timeout=300,
                check=True
            )
            duration = int(time.time() - start_t)
            return res.stdout, duration
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Scan timed out against target {target_host}. The host may be down or firewall blocked. Use 'Import Nmap XML' for offline viva demonstration.")
        except subprocess.CalledProcessError as e:
            err_msg = e.stderr or e.stdout or "Nmap execution returned non-zero exit code."
            raise RuntimeError(f"Nmap process error: {err_msg.strip()}. If offline or network is restricted, use 'Import Nmap XML' to load scan data.")

    @classmethod
    def execute_and_persist_scan(cls, db: Session, target_id: int, scan_profile: str) -> Scan:
        target = db.query(Target).filter(Target.id == target_id).first()
        if not target:
            raise ValueError("Target host record not found.")

        if not target.authorized:
            raise PermissionError("Scanning is disabled until this target is explicitly confirmed as an authorized lab target.")

        scan = Scan(
            project_id=target.project_id,
            target_id=target.id,
            scan_type=scan_profile.upper(),
            status="Running",
            started_at=datetime.now(timezone.utc).replace(tzinfo=None)
        )
        db.add(scan)
        db.commit()
        db.refresh(scan)

        try:
            raw_xml, duration = cls.run_nmap_subprocess(target.host, scan_profile)
            parsed_hosts = cls.parse_nmap_xml(raw_xml)

            scan.status = "Completed"
            scan.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
            scan.duration_seconds = duration
            scan.raw_output = raw_xml[:10000]
            db.commit()

            # Store discovered ports
            for host_data in parsed_hosts:
                for svc in host_data["services"]:
                    port_model = Port(
                        scan_id=scan.id,
                        target_id=target.id,
                        port=svc["port"],
                        protocol=svc["protocol"],
                        state=svc["state"],
                        service=svc["service_name"],
                        product=svc["product"],
                        version=svc["version"]
                    )
                    db.add(port_model)
                    db.commit()

                    ActivityService.log_event(db, target.project_id, "service_discovered", f"Discovered service: {svc['service_name'].upper()} on {target.host}:{svc['port']}")

            ActivityService.log_event(db, target.project_id, "scan_completed", f"Scan completed for {target.host} ({scan_profile.upper()}) in {duration}s")
            return scan

        except Exception as e:
            scan.status = "Failed"
            scan.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
            scan.error_message = str(e)
            db.commit()
            raise e
