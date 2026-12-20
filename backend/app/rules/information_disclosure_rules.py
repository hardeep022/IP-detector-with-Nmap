from app.rules.rule_loader import Rule, RuleRegistry

def _check_version_disclosure(port_data: dict) -> bool:
    product = str(port_data.get("product", "")).strip()
    version = str(port_data.get("version", "")).strip()
    return bool(product or version)

RuleRegistry.register_rule(
    Rule(
        rule_id="REDOPS-INFO-001",
        name="Service Version Information Disclosure",
        description="The target service reveals specific software banner, product name, or version information during enumeration.",
        category="Information Disclosure",
        severity="Low",
        confidence="High",
        recommendation="Configure service banners to suppress product and version numbers to minimize reconnaissance footprint.",
        condition_func=_check_version_disclosure,
        mitre_techniques=[
            {
                "technique_id": "T1082",
                "rationale": "Relevant ATT&CK Technique — System and software product information disclosure."
            }
        ]
    )
)
