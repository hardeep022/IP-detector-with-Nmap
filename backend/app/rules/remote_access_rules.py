from app.rules.rule_loader import Rule, RuleRegistry

def _check_remote_access(port_data: dict) -> bool:
    port = port_data.get("port", 0)
    svc = str(port_data.get("service", "")).lower()
    return port in [22, 3389, 23] or any(k in svc for k in ["ssh", "rdp", "telnet", "ms-wbt-server"])

def _check_legacy_unencrypted(port_data: dict) -> bool:
    port = port_data.get("port", 0)
    svc = str(port_data.get("service", "")).lower()
    return port in [21, 23] or any(k in svc for k in ["telnet", "ftp"])

RuleRegistry.register_rule(
    Rule(
        rule_id="REDOPS-ADMIN-001",
        name="Exposed Remote Administration Interface",
        description="A remote administrative interface (SSH / RDP / Telnet) is directly reachable on the target network interface.",
        category="Remote Administration",
        severity="High",
        confidence="High",
        recommendation="Restrict access using VPN access controls, enforce strong multi-factor authentication, and place admin services on isolated management VLANs.",
        condition_func=_check_remote_access,
        mitre_techniques=[
            {
                "technique_id": "T1021.001",
                "rationale": "Relevant ATT&CK Technique — Remote Desktop Protocol exposure allows potential remote administrative connection."
            },
            {
                "technique_id": "T1021.004",
                "rationale": "Relevant ATT&CK Technique — Exposed SSH service enables remote command line administration."
            }
        ]
    )
)

RuleRegistry.register_rule(
    Rule(
        rule_id="REDOPS-ADMIN-002",
        name="Unencrypted Legacy Protocol Exposure",
        description="An unencrypted administration protocol (Telnet/FTP) transmits credentials in cleartext over the network.",
        category="Remote Administration",
        severity="High",
        confidence="High",
        recommendation="Disable legacy unencrypted protocols immediately and enforce encrypted protocols such as SSH or SFTP.",
        condition_func=_check_legacy_unencrypted,
        mitre_techniques=[
            {
                "technique_id": "T1021.002",
                "rationale": "Relevant ATT&CK Technique — Cleartext administrative protocol transmission increases sniffing risk."
            }
        ]
    )
)
