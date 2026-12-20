from app.rules.rule_loader import Rule, RuleRegistry

def _check_web_service(port_data: dict) -> bool:
    port = port_data.get("port", 0)
    svc = str(port_data.get("service", "")).lower()
    return port in [80, 443, 8080, 8443] or any(k in svc for k in ["http", "https"])

RuleRegistry.register_rule(
    Rule(
        rule_id="REDOPS-WEB-001",
        name="HTTP Service Exposed",
        description="An active HTTP/HTTPS web service was discovered during target reconnaissance.",
        category="Web Security",
        severity="Informational",
        confidence="High",
        recommendation="Conduct web application vulnerability scanning, verify TLS configurations, and ensure proper authentication endpoints.",
        condition_func=_check_web_service,
        mitre_techniques=[
            {
                "technique_id": "T1190",
                "rationale": "Relevant ATT&CK Technique — Exposed public-facing HTTP web service application."
            }
        ]
    )
)
