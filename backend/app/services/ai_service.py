import httpx
from app.core.config import settings
from app.schemas.ai import AIAnalysisRes

class AIService:

    @classmethod
    async def analyze_finding(cls, finding_title: str, severity: str, cvss_score: float, affected_target: str, affected_port: str, evidence: str, description: str) -> AIAnalysisRes:
        # Check if AI_API_KEY is configured
        if settings.AI_API_KEY and settings.AI_API_KEY.strip() and settings.AI_PROVIDER != "mock":
            try:
                return await cls._call_live_ai_api(
                    finding_title, severity, cvss_score, affected_target, affected_port, evidence, description
                )
            except Exception as e:
                # Fallback gracefully to offline mock mode on connection error
                print(f"[AI Service Warning] Live API failed ({str(e)}), falling back to Security Analyst Mock Engine.")
                return cls._generate_mock_analysis(
                    finding_title, severity, cvss_score, affected_target, affected_port, evidence, description
                )
        else:
            return cls._generate_mock_analysis(
                finding_title, severity, cvss_score, affected_target, affected_port, evidence, description
            )

    @classmethod
    async def _call_live_ai_api(cls, title: str, severity: str, cvss: float, target: str, port: str, evidence: str, desc: str) -> AIAnalysisRes:
        prompt = f"""
You are an expert AI Security Analyst performing attack surface analysis for an authorized cybersecurity lab assessment.
Analyze the following security finding:
- Title: {title}
- Severity: {severity} (CVSS: {cvss})
- Target: {target} (Port/Service: {port})
- Description: {desc}
- Evidence: {evidence}

Provide a JSON response with the exact keys:
"executive_explanation", "why_it_matters", "evidence_interpretation", "potential_impact", "recommended_remediation", "suggested_next_step"
Do NOT suggest autonomous attacks or exploits. Focus purely on defensive posture, risk explanation, and remediation guidance.
"""
        headers = {
            "Authorization": f"Bearer {settings.AI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.AI_MODEL,
            "messages": [
                {"role": "system", "content": "You are a professional SOC AI Security Analyst focused on defensive threat analysis and risk mitigation."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"}
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            res = await client.post(settings.AI_API_URL, json=payload, headers=headers)
            res.raise_for_status()
            data = res.json()
            content = data["choices"][0]["message"]["content"]
            import json
            parsed = json.loads(content)
            
            return AIAnalysisRes(
                finding_id=0,
                title=title,
                executive_explanation=parsed.get("executive_explanation", "Analysis completed."),
                why_it_matters=parsed.get("why_it_matters", "Presents security risk to host."),
                evidence_interpretation=parsed.get("evidence_interpretation", evidence),
                potential_impact=parsed.get("potential_impact", "Potential compromise of system confidentiality or integrity."),
                recommended_remediation=parsed.get("recommended_remediation", "Apply vendor updates."),
                suggested_next_step=parsed.get("suggested_next_step", "Verify patch installation with follow-up scan."),
                is_mock=False
            )

    @classmethod
    def _generate_mock_analysis(cls, title: str, severity: str, cvss: float, target: str, port: str, evidence: str, desc: str) -> AIAnalysisRes:
        t_lower = title.lower()
        
        if "vsftpd" in t_lower or "backdoor" in t_lower:
            exec_exp = "The target host is executing vsftpd 2.3.4, a legacy FTP daemon version compiled with an unauthenticated backdoor command execution handler."
            why_matters = "This vulnerability permits remote unauthenticated operators to gain immediate administrative command shell access on the underlying target system."
            evid_interp = f"Banner correlation on host {target}:{port} confirmed presence of vsftpd 2.3.4 build string."
            impact = "Full system compromise, unauthorized file extraction, administrative privilege escalation, and lateral movement vector."
            remediation = "1. Terminate vsftpd service immediately (`systemctl stop vsftpd`).\n2. Purge binary package and update to patched vsftpd (>= 3.0.3) or OpenSSH SFTP.\n3. Enforce strict firewall rules restricting FTP access."
            next_step = "Run an authorized configuration audit on host accounts to verify no persistent backdoor accounts were injected."
        elif "apache" in t_lower or "http" in t_lower:
            exec_exp = "The web server software version is outdated and contains known public vulnerability disclosures affecting HTTP parsing."
            why_matters = "Exposed HTTP endpoints on public or lab segments allow arbitrary request smuggling, memory leaks, or denial-of-service conditions."
            evid_interp = f"Nmap service response captured server HTTP response headers indicating legacy release on port {port}."
            impact = "Defacement, unauthorized access to sensitive web root documents, session hijacking, or web application bypass."
            remediation = "Upgrade Apache HTTP Server to the latest stable release (2.4.x). Disable unused module extensions and enable ModSecurity WAF rules."
            next_step = "Perform authorized web application enumeration against endpoint routes using security scanner benchmarks."
        elif "cleartext" in t_lower or "telnet" in t_lower or "ftp" in t_lower:
            exec_exp = "An unencrypted network service protocol is active and exposed on the target host."
            why_matters = "Authentication parameters, passwords, and command streams are broadcast across the network segment without cryptographic protection."
            evid_interp = f"Active connection listening on port {port} confirmed cleartext protocol binding."
            impact = "Man-in-the-Middle (MitM) credential sniffing, session hijacking, and network traffic eavesdropping."
            remediation = "Disable cleartext protocols (Telnet/FTP). Enforce mandatory TLS/SSH encryption for all administrative remote access."
            next_step = "Audit network switch port security and mandate 802.1X authentication."
        else:
            exec_exp = f"Automated scan findings identified a potential {severity} security risk associated with service '{port}'."
            why_matters = "Misconfigured or unpatched lab services expand the target attack surface and expose internal system interfaces."
            evid_interp = f"Diagnostic proof gathered: {evidence or desc}"
            impact = "Increased risk of unauthorized network access, service degradation, or data disclosure."
            remediation = "Restrict network access via host firewalls (iptables/ufw) and upgrade the underlying service software to the latest release."
            next_step = "Re-scan host using detailed vulnerability assessment scripts once remediation is applied."

        return AIAnalysisRes(
            finding_id=0,
            summary=exec_exp,
            why_it_matters=why_matters,
            impact=impact,
            recommendation=remediation,
            next_step=next_step,
            observed_fact=evid_interp,
            real_world_example="Consider an online organization where exposed network services without access controls allow external probes to map application infrastructure.",
            hypothetical_attack_scenario="An attacker could investigate the exposed port, search for unpatched software flaws, and potentially attempt unauthorized access.",
            business_impact="Potential service disruption, compliance non-conformance, and reputational risk.",
            what_was_not_proven="This assessment did not demonstrate active exploitation, credential theft, or unauthorized data access.",
            executive_explanation=exec_exp,
            evidence_interpretation=evid_interp,
            potential_impact=impact,
            recommended_remediation=remediation,
            suggested_next_step=next_step,
            is_mock=True
        )
