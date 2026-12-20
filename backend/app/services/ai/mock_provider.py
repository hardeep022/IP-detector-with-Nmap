from typing import Dict, Any, List
from app.services.ai.provider import AIProvider
from app.services.ai.schemas import AIAnalysisSchema, ProjectSummarySchema, AIQuestionResponse

class MockAIProvider(AIProvider):

    async def analyze_finding(
        self,
        project_name: str,
        target_host: str,
        target_type: str,
        title: str,
        description: str,
        severity: str,
        risk_score: float,
        confidence: str,
        port_str: str,
        evidence: str,
        rule_id: str
    ) -> AIAnalysisSchema:
        # Extract port number and clean service name from port_str (e.g. "22/ssh" or "22")
        port_num = None
        svc_name = ""
        if "/" in port_str:
            parts = port_str.split("/")
            try:
                port_num = int(parts[0].strip())
            except ValueError:
                pass
            svc_name = parts[1].strip().lower()
        else:
            try:
                port_num = int(port_str.strip())
            except ValueError:
                svc_name = port_str.strip().lower()

        title_lower = title.lower()
        evidence_lower = (evidence or "").lower()

        # 1. Category Classification & Tailored Real-World Storytelling (Strict Port/Service Matching)
        if port_num == 22 or svc_name == "ssh" or "ssh" in title_lower or ("port 22" in evidence_lower and "3389" not in evidence_lower):
            observed = f"TCP/22 was identified as open on target host {target_host} running SSH administrative service."
            why = "SSH provides remote terminal and administrative shell access. While secure when using key-based authentication, exposing SSH directly enables automated dictionary guessing and server banner identification."
            story = (
                "Imagine a cloud-based software startup hosting customer web applications on cloud instances. "
                "Developers configure SSH to quickly deploy code updates directly from various branch offices without a centralized VPN. "
                "Because port 22 is reachable across the broader network, automated scanners constantly probe the endpoint, attempting thousands of common username and password combinations daily. "
                "If any team member chooses a weak password or leaves default credentials enabled, unauthorized access could lead to source code tampering and service downtime."
            )
            scenario = (
                "An attacker could identify the open SSH daemon and record the exact software version from the banner. "
                "They might then initiate automated credential-guessing against standard accounts. "
                "If successful, the attacker could establish an interactive shell, inspect environment variables, and seek lateral access to adjacent database instances."
            )
            biz_impact = "Risk of unauthorized administrative command execution, source code theft, cloud infrastructure hijacking, and service downtime."
            recom = "1. Enforce public-key authentication only and disable password-based SSH login.\n2. Disable root login in sshd_config.\n3. Implement IP allowlisting, fail2ban rate limiting, or a VPN gateway."
            not_proven = "This assessment did NOT attempt password brute-force guessing, did NOT access SSH accounts, and did NOT execute shell commands."
            suggested_sev = "High" if severity == "High" else "Medium"

        elif port_num == 3389 or svc_name in ["rdp", "ms-wbt-server"] or "rdp" in title_lower or "remote desktop" in title_lower:
            observed = f"TCP/3389 was identified as open on target host {target_host} associated with Microsoft Remote Desktop Protocol."
            why = "RDP is a high-privilege remote administrative service designed for system management. Unrestricted exposure creates a direct network entry point that demands strict access isolation and monitoring."
            story = (
                "Imagine a regional logistics company where IT staff need to remotely manage warehouse dispatch servers from home. "
                "To simplify access, the administrator configures RDP directly on the external firewall. "
                "Because the service is exposed to the broader network, any unauthorized entity scanning the perimeter can immediately detect the login prompt. "
                "If passwords are predictable or multi-factor authentication is omitted, unauthorized third parties can attempt password-guessing or exploit remote management flaws, "
                "ultimately compromising the administrative desktop and disrupting order fulfilment across the supply chain."
            )
            scenario = (
                "An attacker could first discover the open RDP port during network reconnaissance. "
                "They might next analyze the login interface for supported encryption protocols and username enumeration behaviors. "
                "If weak credentials or missing MFA existed, the attacker could attempt brute-force authentication. "
                "Upon hypothetical access, they might attempt privilege escalation and seek lateral movement to interconnected corporate servers."
            )
            biz_impact = "Unauthorized control of administrative workstations, potential deployment of unauthorized software, operational disruption, and compromise of confidential logistics records."
            recom = "1. Restrict RDP access exclusively behind an enterprise VPN or bastion gateway with MFA.\n2. Enforce Network Level Authentication (NLA).\n3. Implement account lockout policies and monitor failed logon events."
            not_proven = "This assessment did NOT perform credential brute-forcing, did NOT obtain passwords, and did NOT attempt interactive logon or privilege escalation."
            suggested_sev = "High"

        elif port_num == 445 or svc_name in ["smb", "microsoft-ds"] or "smb" in title_lower or "445" in port_str:
            observed = f"TCP/445 was identified as open on {target_host} running Windows SMB service."
            why = "Server Message Block (SMB) handles file, printer, and IPC sharing across Windows environments. Exposing SMB directly without strict network boundaries allows unauthenticated service discovery and lateral movement exploration."
            story = (
                "Consider a healthcare clinic that maintains shared folders on a central server for patient records and laboratory reports. "
                "During a network upgrade, the file-sharing service is left reachable across unsegmented subnets without strict access boundaries. "
                "A non-authorized device on the local network can readily enumerate the server's presence and negotiate legacy file-sharing protocols. "
                "If unpatched protocol vulnerabilities or unauthenticated guest access were present, a bad actor could gain access to shared documents, "
                "jeopardizing patient confidentiality and risking regulatory penalties under data protection mandates."
            )
            scenario = (
                "An attacker could identify the open SMB port during initial port scanning. "
                "They might query dialect negotiation headers to determine Windows build versions and protocol dialect support. "
                "If legacy dialects (such as SMBv1) or unpatched remote vulnerabilities were present, an attacker could potentially attempt protocol-level exploit sequences to achieve remote execution and lateral persistence."
            )
            biz_impact = "Potential loss of sensitive organizational files, lateral movement across corporate domain controllers, ransomware propagation risk, and regulatory compliance violations."
            recom = "1. Restrict TCP/445 at firewall boundaries to authorized administrative subnets.\n2. Permanently disable legacy SMBv1 protocols.\n3. Require SMB message signing and encryption (SMB 3.0+)."
            not_proven = "This assessment did NOT access confidential files, did NOT transmit exploit payloads, and did NOT extract domain credentials."
            suggested_sev = "Critical"

        elif port_num in [3306, 5432, 1433, 1521, 27017] or svc_name in ["mysql", "postgresql", "postgres", "mssql", "mongodb", "database"] or "database" in title_lower:
            observed = f"Database service port ({port_str}) was identified as open on {target_host}."
            why = "Databases contain critical business data, customer records, and credentials. Direct network exposure without application-tier isolation significantly elevates the risk of unauthenticated database queries or credential interception."
            story = (
                "Consider a university that operates a centralized student management system containing academic transcripts, financial aid records, and faculty credentials. "
                "During maintenance, the database listening address is changed to allow direct remote administrative connections. "
                "Because database ports are reachable across broader networks, rogue users can directly query the database listener. "
                "If authentication mechanisms are bypassed or administrative passwords discovered, unauthorized parties could alter grades, export personal student identities, and compromise institutional integrity."
            )
            scenario = (
                "An attacker could detect the database listener during reconnaissance. "
                "They might probe supported authentication methods (e.g. MD5, SCRAM) and test for default administrative accounts. "
                "If weak database configurations existed, an attacker could potentially extract tables, dump password hashes, or utilize database functions to interact with the underlying host OS."
            )
            biz_impact = "Catastrophic data breach, violation of privacy laws, loss of institutional reputation, and costly forensic recovery operations."
            recom = "1. Bind database services strictly to localhost or private application subnets.\n2. Disallow direct remote database access; enforce TLS connection encryption.\n3. Implement strong role-based access control and database audit logging."
            not_proven = "This assessment did NOT query database tables, did NOT extract records, and did NOT attempt authentication bypass."
            suggested_sev = "Critical"

        elif port_num in [80, 443, 8080, 8443] or svc_name in ["http", "https", "apache", "nginx", "web"] or "http" in title_lower or "web" in title_lower or "ssl" in title_lower:
            observed = f"HTTP/HTTPS web service ({port_str}) was identified as open on {target_host}."
            why = "Web services serve as public-facing gateways into application logic. Exposing cleartext HTTP allows request header inspection, while outdated web servers may disclose version information that aids targeted vulnerability research."
            story = (
                "Imagine an online retail platform where customers browse product catalogs and place orders. "
                "The web server communicates over cleartext HTTP on port 80 without automatically enforcing HTTPS encryption. "
                "When customers access the storefront over shared or public Wi-Fi networks, unencrypted session cookies and browsing requests can be passively observed by network eavesdroppers. "
                "Furthermore, detailed server banners reveal exact server software versions, allowing malicious actors to identify specific known software vulnerabilities without extensive exploration."
            )
            scenario = (
                "An attacker could browse the exposed HTTP web service and capture server response headers. "
                "They might inspect web application endpoints for injection flaws, authentication bypasses, or insecure direct object references. "
                "If a web application vulnerability existed, an attacker could potentially execute unauthorized actions on behalf of legitimate users or manipulate application data."
            )
            biz_impact = "Potential exposure of user session tokens, customer trust erosion, search engine penalties for insecure transport, and compliance non-conformity."
            recom = "1. Configure automatic HTTP-to-HTTPS (port 443) redirection with HSTS headers enabled.\n2. Suppress detailed server version banners in web server configuration.\n3. Regularly scan web applications with automated vulnerability scanners."
            not_proven = "This assessment did NOT intercept customer traffic, did NOT exploit web application flaws, and did NOT access backend source files."
            suggested_sev = "Informational" if (port_num == 443 or svc_name == "https" or "https" in title_lower) else "Medium"

        elif "surface" in title_lower or "surface" in description.lower():
            observed = f"Multiple open ports ({port_str}) were enumerated on {target_host}, indicating an expanded network attack surface."
            why = "Every additional listening port increases the number of potential entry vectors into an operating system. A large attack surface provides attackers with multiple angles to investigate and exploit."
            story = (
                "Consider a manufacturing company with industrial control systems and administrative workstations on the same campus network. "
                "Over time, various teams install software packages, each opening listening ports for diagnostics, file sharing, and remote access. "
                "Because there is no centralized port decommissioning policy, dozens of legacy services remain active unnoticed. "
                "An external auditor or malicious intruder who connects to the network discovers numerous potential doors into the facility, "
                "significantly increasing the likelihood of finding at least one overlooked or unpatched service."
            )
            scenario = (
                "An attacker could perform comprehensive port scanning to map all available services across the host. "
                "They might catalog each service by version, prioritize the least-maintained components, and systematically investigate each service for misconfigurations. "
                "Finding just one vulnerable daemon could allow initial access to the entire host."
            )
            biz_impact = "Increased maintenance complexity, elevated risk of unmonitored service compromise, and higher probability of successful perimeter penetration."
            recom = "1. Perform regular port audits and disable unused system daemons.\n2. Implement a 'default-deny' host firewall policy.\n3. Restrict administrative services to dedicated management VLANs."
            not_proven = "This assessment did NOT probe private daemons for zero-day vulnerabilities and did NOT attempt lateral penetration."
            suggested_sev = "Medium"

        else:
            observed = f"Service on {port_str} was identified as open on {target_host} with description: {description}."
            why = f"The identified service ({title}) exposes network endpoints that require structured configuration review and defensive verification."
            story = (
                f"Imagine a financial services company operating internal microservices to handle customer account queries. "
                f"When a new service component is deployed on {port_str}, default configuration parameters allow broad network discoverability. "
                f"An unauthorized user exploring the internal subnet can observe the active service and determine its technical purpose. "
                f"If security hardening standards are not applied, the exposed service becomes an attractive candidate for further unauthorized investigation."
            )
            scenario = (
                "An attacker could observe the active network service, investigate its protocol specifications, and evaluate its response to unexpected inputs. "
                "If software flaws or missing access controls existed, the service could potentially be leveraged for unauthorized data queries."
            )
            biz_impact = "Potential operational disruption, unauthorized data exposure, and increased incident response overhead."
            recom = f"1. Review access requirements for {port_str} on {target_host}.\n2. Apply defense-in-depth access control lists.\n3. Maintain comprehensive audit logs for all connection attempts."
            not_proven = "This assessment did NOT exploit the service, did NOT steal credentials, and did NOT access confidential data."
            suggested_sev = severity

        return AIAnalysisSchema(
            summary=f"Analysis of {title} on {target_host} ({port_str}). {why}",
            observed_fact=observed,
            why_it_matters=why,
            real_world_example=story,
            hypothetical_attack_scenario=scenario,
            business_impact=biz_impact,
            potential_impact=f"HYPOTHETICAL IMPACT: {biz_impact}",
            evidence_interpretation=f"OBSERVED FACT: {observed}\nINFERENCE: {why}",
            recommended_action=recom,
            what_was_not_proven=not_proven,
            next_investigation_step=f"Verify host firewall rules and review service configuration files on {target_host}:{port_str}.",
            severity_assessment=suggested_sev,
            severity_reason=f"Suggested severity '{suggested_sev}' reflects network exposure level and service protocol criticality.",
            confidence_assessment=confidence or "High",
            limitations=[
                "SIMULATED AI ANALYSIS — Offline Security Analyst Engine",
                "Analysis is based strictly on port enumeration evidence and does NOT perform exploitation.",
                "Real-world examples are illustrative educational analogies using generic hypothetical organizations."
            ]
        )

    async def summarize_project(
        self,
        project_name: str,
        total_targets: int,
        total_findings: int,
        findings_summary: List[Dict[str, Any]]
    ) -> ProjectSummarySchema:
        if total_findings == 0:
            return ProjectSummarySchema(
                executive_summary=f"Project '{project_name}' currently contains no analyzed findings.",
                overall_risk_assessment="Low",
                top_findings=[],
                most_important_observations=["No open ports or rule findings identified."],
                recommended_priorities=["Perform initial Nmap reconnaissance scan."],
                limitations=["No findings available to summarize."]
            )

        top_titles = [f["title"] for f in findings_summary[:3]]
        return ProjectSummarySchema(
            executive_summary=f"Project '{project_name}' evaluates {total_targets} lab targets with {total_findings} security findings.",
            overall_risk_assessment="High" if total_findings > 2 else "Medium",
            top_findings=top_titles,
            most_important_observations=[
                "Remote administrative interfaces (SMB / RDP) detected on Windows lab hosts.",
                "Unencrypted protocol banners exposed during network discovery."
            ],
            recommended_priorities=[
                "Immediately restrict TCP/445 SMB and TCP/3389 RDP exposure via firewall controls.",
                "Disable cleartext administration protocols."
            ],
            limitations=[
                "SIMULATED AI ANALYSIS — Offline Demo Mode",
                "Summary is generated strictly from project findings database."
            ]
        )

    async def answer_question(
        self,
        project_name: str,
        question: str,
        context_findings: List[Dict[str, Any]]
    ) -> AIQuestionResponse:
        q_lower = question.lower()
        
        if "highest" in q_lower or "critical" in q_lower:
            ans = "The highest-risk finding is the Exposed Remote Administration Service (SMBv1) on 192.168.56.10:445 with a risk score of 94.5/100."
            supp = ["Exposed Remote Administration Service (Legacy SMBv1)"]
        elif "surface" in q_lower or "attack" in q_lower:
            ans = "The attack surface is primarily driven by exposed administrative services (SMB 445, RDP 3389, SSH 22) and web servers (HTTP 80)."
            supp = ["Large Attack Surface Exposure", "Exposed Remote Desktop Protocol (RDP Encryption)"]
        elif "prioritize" in q_lower or "first" in q_lower:
            ans = "Prioritize restricting TCP/445 (SMB) and TCP/3389 (RDP) on Windows Lab target 192.168.56.10 before addressing informational HTTP web service findings."
            supp = ["Exposed Remote Administration Service (Legacy SMBv1)", "Exposed Remote Desktop Protocol (RDP Encryption)"]
        else:
            ans = f"Based on Project '{project_name}' posture, {len(context_findings)} findings were evaluated. Main concern is unsegmented remote management services."
            supp = [f["title"] for f in context_findings[:2]]

        return AIQuestionResponse(
            answer=ans,
            supporting_findings=supp,
            limitations=["SIMULATED AI ANALYSIS — Answers generated strictly from project telemetry data."]
        )
