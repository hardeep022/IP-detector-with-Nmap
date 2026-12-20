from app.rules.rule_loader import Rule, RuleRegistry

def _check_large_surface(host_summary_data: dict) -> bool:
    open_ports_count = host_summary_data.get("open_ports_count", 0)
    return open_ports_count >= 3

RuleRegistry.register_rule(
    Rule(
        rule_id="REDOPS-SURFACE-001",
        name="Large Attack Surface Exposure",
        description="Multiple network services were enumerated on a single host, expanding the potential attack surface area.",
        category="Attack Surface",
        severity="Medium",
        confidence="High",
        recommendation="Review running network services and apply host-based firewall rules to restrict unnecessary port exposure.",
        condition_func=_check_large_surface,
        mitre_techniques=[
            {
                "technique_id": "T1046",
                "rationale": "Relevant ATT&CK Technique — Network service scanning and port enumeration discovery."
            }
        ]
    )
)
