import re
import io
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import models

# ReportLab imports for PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable, KeepTogether
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and draw total page numbers 'Page X of Y'
    along with running headers and footers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        if self._pageNumber == 1:
            # Skip header/footer on cover page
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Header
        self.drawString(54, 11 * 72 - 36, "RedOps AI — Security Assessment Report")
        self.drawRightString(8.5 * 72 - 54, 11 * 72 - 36, "AUTHORIZED SECURITY LAB")
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 11 * 72 - 42, 8.5 * 72 - 54, 11 * 72 - 42)

        # Footer
        self.line(54, 46, 8.5 * 72 - 54, 46)
        self.drawString(54, 32, "© 2026 Hardeep Singh — RedOps AI")
        self.drawRightString(8.5 * 72 - 54, 32, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def mask_secrets(text: Optional[str]) -> str:
    """
    Filter passwords, API keys, bearer tokens, AWS credentials, and private keys from text.
    """
    if not text:
        return "Not available."

    # Redact private key blocks
    text = re.sub(
        r'-----BEGIN (?:[A-Z ]+) PRIVATE KEY-----[\s\S]*?-----END (?:[A-Z ]+) PRIVATE KEY-----',
        '[REDACTED PRIVATE KEY]',
        text
    )

    # Redact AWS keys
    text = re.sub(r'AKIA[0-9A-Z]{16}', '[REDACTED AWS KEY]', text)

    # Redact key-value pairs for passwords, tokens, api keys
    pattern = r'(?i)(password|passwd|pwd|secret|api[_-]?key|bearer\s+|token|auth[_-]?token)[:=]\s*[\'"]?([^\s\'";,\}\]\>]+)[\'"]?'
    text = re.sub(pattern, r'\1: [REDACTED SECRET]', text)

    return text


class ReportService:

    @staticmethod
    def collect_report_data(project_id: int, db: Session) -> Dict[str, Any]:
        """
        Collect and structure all database entities for the project report.
        """
        project = db.query(models.Project).filter(models.Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project #{project_id} not found.")

        targets = db.query(models.Target).filter(models.Target.project_id == project_id).all()
        scans = db.query(models.Scan).filter(models.Scan.project_id == project_id).all()

        target_ids = [t.id for t in targets]
        ports = db.query(models.Port).filter(models.Port.target_id.in_(target_ids)).all() if target_ids else []

        findings = (
            db.query(models.Finding)
            .filter(models.Finding.project_id == project_id)
            .order_by(desc(models.Finding.risk_score))
            .all()
        )

        finding_ids = [f.id for f in findings]

        evidences = (
            db.query(models.Evidence)
            .filter(models.Evidence.finding_id.in_(finding_ids))
            .all()
            if finding_ids else []
        )

        ai_analyses = (
            db.query(models.AIAnalysis)
            .filter(models.AIAnalysis.finding_id.in_(finding_ids), models.AIAnalysis.is_latest == True)
            .all()
            if finding_ids else []
        )

        finding_techniques = (
            db.query(models.FindingTechnique)
            .filter(models.FindingTechnique.finding_id.in_(finding_ids))
            .all()
            if finding_ids else []
        )

        # High-level statistics
        total_targets = len(targets)
        authorized_targets = sum(1 for t in targets if t.authorized)
        total_ports = len(ports)
        total_findings = len(findings)
        
        severity_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}
        for f in findings:
            sev = f.severity if f.severity in severity_counts else "Medium"
            severity_counts[sev] += 1

        highest_risk_score = max([f.risk_score for f in findings], default=0.0)
        overall_risk_score = round(sum(f.risk_score for f in findings) / max(total_findings, 1), 1)

        is_simulated = any(f.source == "simulated" for f in findings) or any("simulated" in (t.description or "").lower() for t in targets)

        return {
            "project": project,
            "targets": targets,
            "scans": scans,
            "ports": ports,
            "findings": findings,
            "evidences": evidences,
            "ai_analyses": ai_analyses,
            "finding_techniques": finding_techniques,
            "metrics": {
                "total_targets": total_targets,
                "authorized_targets": authorized_targets,
                "total_ports": total_ports,
                "total_findings": total_findings,
                "severity_counts": severity_counts,
                "highest_risk_score": highest_risk_score,
                "overall_risk_score": overall_risk_score,
                "is_simulated": is_simulated,
            },
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        }

    @staticmethod
    def generate_html_report(project_id: int, db: Session) -> str:
        data = ReportService.collect_report_data(project_id, db)
        proj = data["project"]
        metrics = data["metrics"]
        targets = data["targets"]
        scans = data["scans"]
        ports = data["ports"]
        findings = data["findings"]
        evidences = data["evidences"]
        ai_analyses = data["ai_analyses"]
        techniques = data["finding_techniques"]

        has_simulated = metrics["is_simulated"] or any("SIMULATED" in (t.description or "") or "203.0.113." in t.host for t in targets)
        simulated_badge = """<span class="badge simulated-badge">SIMULATED LAB DATA</span>""" if has_simulated else ""
        simulated_notice = """
        <div style="background:#451a03; border: 2px solid #ea580c; border-radius: 8px; padding: 15px; margin: 20px 0; color: #ffedd5; font-size: 13px; font-weight: bold; text-align: center;">
            ⚠️ SIMULATED DEMONSTRATION DATA — This assessment does not represent a real Internet host or real security findings.
        </div>
        """ if has_simulated else ""

        # Executive summary AI paragraph if available
        latest_ai = ai_analyses[0] if ai_analyses else None
        ai_summary_section = ""
        if latest_ai:
            ai_summary_section = f"""
            <div class="ai-box">
                <div class="ai-badge">AI-GENERATED SUMMARY</div>
                <p><strong>Security Analyst Insight:</strong> {mask_secrets(latest_ai.summary)}</p>
                <p><strong>Primary Recommendation:</strong> {mask_secrets(latest_ai.recommendation)}</p>
                <p class="ai-disclaimer"><em>Note: AI-generated content requires human verification.</em></p>
            </div>
            """

        # Target Overview rows
        target_rows = ""
        if targets:
            for t in targets:
                t_ports = [p for p in ports if p.target_id == t.id]
                t_findings = [f for f in findings if f.target_id == t.id]
                t_risk = round(sum(f.risk_score for f in t_findings) / max(len(t_findings), 1), 1) if t_findings else 0.0
                auth_str = "Authorized Lab" if t.authorized else "Incomplete Authorization"
                target_rows += f"""
                <tr>
                    <td><strong>{t.host}</strong></td>
                    <td>{t.target_type}</td>
                    <td><span class="status-pill {'authorized' if t.authorized else 'unauthorized'}">{auth_str}</span></td>
                    <td>{t.description or 'Not available.'}</td>
                    <td>{len(t_ports)}</td>
                    <td>{len(t_findings)}</td>
                    <td><strong>{t_risk} / 100</strong></td>
                </tr>
                """
        else:
            target_rows = "<tr><td colspan='7'>Not available. No targets registered.</td></tr>"

        # Reconnaissance scan history rows
        scan_rows = ""
        if scans:
            for s in scans:
                target_host = next((t.host for t in targets if t.id == s.target_id), "Unknown Target")
                scan_rows += f"""
                <tr>
                    <td>{s.started_at.strftime('%Y-%m-%d %H:%M') if s.started_at else 'Not available.'}</td>
                    <td>{target_host}</td>
                    <td>{s.scan_type}</td>
                    <td><span class="status-pill completed">{s.status}</span></td>
                    <td>{s.duration_seconds}s</td>
                </tr>
                """
        else:
            scan_rows = "<tr><td colspan='5'>Not available. No scan history.</td></tr>"

        # Discovered services rows
        service_rows = ""
        if ports:
            for p in ports:
                t_host = next((t.host for t in targets if t.id == p.target_id), "Target")
                service_rows += f"""
                <tr>
                    <td>{t_host}</td>
                    <td><strong>{p.port}</strong> / {p.protocol}</td>
                    <td><span class="state-pill open">{p.state}</span></td>
                    <td>{p.service}</td>
                    <td>{p.product or 'Not available.'}</td>
                    <td>{p.version or 'Not available.'}</td>
                </tr>
                """
        else:
            service_rows = "<tr><td colspan='6'>Not available. No open ports discovered.</td></tr>"

        # Security Findings Cards
        finding_cards = ""
        if findings:
            for idx, f in enumerate(findings, 1):
                t_host = next((t.host for t in targets if t.id == f.target_id), "Target")
                p_str = f"{f.port.port}/{f.port.service}" if f.port else "Host-level"
                sev_class = f.severity.lower()
                finding_cards += f"""
                <div class="finding-card">
                    <div class="finding-header">
                        <div>
                            <span class="finding-id">FINDING #{f.id}</span>
                            <h3>{f.title}</h3>
                        </div>
                        <div class="severity-tag {sev_class}">
                            {f.severity.upper()} — Risk Score: {f.risk_score}/100
                        </div>
                    </div>
                    <div class="finding-meta">
                        <span><strong>Target:</strong> {t_host}</span>
                        <span><strong>Port/Service:</strong> {p_str}</span>
                        <span><strong>Confidence:</strong> {f.confidence}</span>
                        <span><strong>Source:</strong> {f.source}</span>
                        <span><strong>Status:</strong> {f.status}</span>
                    </div>
                    <div class="finding-body">
                        <h4>Description</h4>
                        <p>{mask_secrets(f.description)}</p>
                        <h4>Observed Evidence</h4>
                        <pre>{mask_secrets(f.evidence or 'Not available.')}</pre>
                        <h4>Potential Impact</h4>
                        <p>{mask_secrets(f.impact or 'Not available.')}</p>
                        <h4>Recommendation</h4>
                        <p>{mask_secrets(f.recommendation or 'Not available.')}</p>
                        <div class="risk-breakdown-box">
                            <strong>RedOps AI Risk Breakdown:</strong> Severity Score ({f.severity}) + Exposure Multiplier + Confidence Rating ({f.confidence}).
                            <p class="disclaimer-text"><em>Note: This is an internal RedOps AI prioritization score and is not an official CVSS score.</em></p>
                        </div>
                    </div>
                </div>
                """
        else:
            finding_cards = "<p>Not available. No security findings identified.</p>"

        # MITRE Rows
        mitre_rows = ""
        if techniques:
            for m in techniques:
                f_item = next((f for f in findings if f.id == m.finding_id), None)
                tech = m.technique
                f_title = f_item.title if f_item else "N/A"
                mitre_rows += f"""
                <tr>
                    <td><strong>{tech.technique_id if tech else 'T1046'}</strong></td>
                    <td>{tech.name if tech else 'Network Service Discovery'}</td>
                    <td><span class="tactic-pill">{tech.tactic if tech else 'Reconnaissance'}</span></td>
                    <td>{f_title}</td>
                    <td>{m.mapping_source}</td>
                    <td>{m.confidence}</td>
                    <td>{mask_secrets(m.rationale or 'Relevant ATT&CK Technique')}</td>
                </tr>
                """
        else:
            mitre_rows = "<tr><td colspan='7'>Not available. No MITRE technique mappings recorded.</td></tr>"

        # AI Analysis Cards with Real-World Storytelling
        ai_cards = ""
        if ai_analyses:
            for ai in ai_analyses:
                f_item = next((f for f in findings if f.id == ai.finding_id), None)
                f_title = f_item.title if f_item else f"Finding #{ai.finding_id}"
                observed_text = ai.observed_fact or (f_item.evidence if f_item else "Direct network scan observation.")
                story_text = ai.real_world_example or "Consider a generic organizational network where exposed ports allow unauthenticated service exploration."
                scenario_text = ai.hypothetical_attack_scenario or "An attacker could discover the service, evaluate configuration parameters, and search for unpatched vulnerabilities."
                biz_impact_text = ai.business_impact or ai.impact
                not_proven_text = ai.what_was_not_proven or "This assessment did NOT demonstrate successful exploitation, credential theft, or unauthorized data access."

                ai_cards += f"""
                <div class="ai-analysis-card" style="margin-bottom: 25px; background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 20px;">
                    <div class="ai-card-header" style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 10px; margin-bottom: 15px;">
                        <h4 style="margin: 0; color: #f8fafc; font-size: 16px;">{f_title}</h4>
                        <span class="ai-badge" style="background: #1e3a8a; color: #93c5fd; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold;">AI-GENERATED STORYTELLING ANALYSIS</span>
                    </div>
                    
                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #3b82f6; border-radius: 4px;">
                        <strong style="color: #60a5fa; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">1. What We Actually Observed (Factual Evidence)</strong>
                        <p style="margin: 0; font-size: 13px; color: #f1f5f9;">{mask_secrets(observed_text)}</p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #f59e0b; border-radius: 4px;">
                        <strong style="color: #fbbf24; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">2. Real-World Story Example (Educational Context)</strong>
                        <p style="margin: 0; font-size: 13px; line-height: 1.5; color: #f1f5f9;">{mask_secrets(story_text)}</p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #8b5cf6; border-radius: 4px;">
                        <strong style="color: #a78bfa; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">3. Why It Matters</strong>
                        <p style="margin: 0; font-size: 13px; color: #f1f5f9;">{mask_secrets(ai.why_it_matters)}</p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #ec4899; border-radius: 4px;">
                        <strong style="color: #f472b6; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">4. Hypothetical Attack Scenario (Conditional Threat Progression)</strong>
                        <p style="margin: 0; font-size: 13px; line-height: 1.5; color: #f1f5f9;"><em>{mask_secrets(scenario_text)}</em></p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #ef4444; border-radius: 4px;">
                        <strong style="color: #f87171; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">5. Potential Business Impact</strong>
                        <p style="margin: 0; font-size: 13px; color: #f1f5f9;">{mask_secrets(biz_impact_text)}</p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #052e16; border: 1px solid #166534; border-radius: 4px;">
                        <strong style="color: #4ade80; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">6. What Was NOT Proven (Factuality Guarantee)</strong>
                        <p style="margin: 0; font-size: 12px; color: #bbf7d0;">{mask_secrets(not_proven_text)}</p>
                    </div>

                    <div style="margin: 10px 0; padding: 12px; background: #0f172a; border-left: 4px solid #10b981; border-radius: 4px;">
                        <strong style="color: #34d399; font-size: 11px; text-transform: uppercase; display: block; margin-bottom: 4px;">7. Recommended Action & Defensive Hardening</strong>
                        <p style="margin: 0; font-size: 13px; white-space: pre-line; color: #f1f5f9;">{mask_secrets(ai.recommendation)}</p>
                    </div>

                    <p class="ai-disclaimer" style="font-size: 11px; color: #94a3b8; margin-top: 10px; font-style: italic;">
                        Note: AI-generated content requires human validation. Hypothetical scenarios represent educational threat models and do not assert actual exploitation.
                    </p>
                </div>
                """
        else:
            ai_cards = "<p>Not available. No saved AI security analyses.</p>"

        # Evidence Cards
        evidence_rows = ""
        if evidences:
            for ev in evidences:
                f_item = next((f for f in findings if f.id == ev.finding_id), None)
                f_title = f_item.title if f_item else f"Finding #{ev.finding_id}"
                content_excerpt = mask_secrets(ev.content[:800] + ("..." if len(ev.content) > 800 else ""))
                evidence_rows += f"""
                <div class="evidence-block">
                    <div class="evidence-header">
                        <strong>Evidence #{ev.id} — {ev.evidence_type.upper()}</strong>
                        <span>Associated Finding: {f_title}</span>
                    </div>
                    <pre>{content_excerpt}</pre>
                </div>
                """
        else:
            evidence_rows = "<p>Not available. No raw evidence artifacts attached.</p>"

        # Prioritized Remediation Plan Table
        remediation_rows = ""
        if findings:
            sorted_findings = sorted(findings, key=lambda x: x.risk_score, reverse=True)
            for idx, f in enumerate(sorted_findings, 1):
                p_label = f"P{idx}" if idx <= 3 else f"P{idx}"
                remediation_rows += f"""
                <tr>
                    <td><strong class="priority-tag">{p_label}</strong></td>
                    <td>{f.title}</td>
                    <td><strong>{f.risk_score} / 100 ({f.severity})</strong></td>
                    <td>{mask_secrets(f.recommendation or 'Apply security patches and baseline configs.')}</td>
                    <td><span class="status-pill open">{f.status.upper()}</span></td>
                </tr>
                """
        else:
            remediation_rows = "<tr><td colspan='5'>Not available. No remediation items.</td></tr>"

        html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RedOps AI — Executive Security Assessment Report</title>
    <style>
        :root {{
            --bg-main: #0f172a;
            --card-bg: #1e293b;
            --border-color: #334155;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --primary-blue: #3b82f6;
            --accent-red: #ef4444;
            --accent-amber: #f59e0b;
            --accent-green: #10b981;
        }}
        body {{
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background-color: #0f172a;
            color: #f8fafc;
            margin: 0;
            padding: 40px 20px;
            line-height: 1.6;
        }}
        .report-container {{
            max-width: 1000px;
            margin: 0 auto;
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
            padding: 40px;
        }}
        
        /* Cover Page */
        .cover-page {{
            text-align: center;
            border-bottom: 2px solid #334155;
            padding-bottom: 40px;
            margin-bottom: 40px;
        }}
        .cover-logo {{
            font-size: 36px;
            font-weight: 800;
            letter-spacing: 2px;
            color: #3b82f6;
            margin-bottom: 10px;
        }}
        .cover-title {{
            font-size: 24px;
            font-weight: 600;
            color: #f8fafc;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 30px;
        }}
        .cover-meta {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            max-width: 600px;
            margin: 0 auto 20px auto;
            text-align: left;
            background: #0f172a;
            padding: 20px;
            border-radius: 8px;
            border: 1px solid #334155;
        }}
        .cover-meta item {{
            font-size: 14px;
        }}
        .badge {{
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }}
        .auth-badge {{ background: #065f46; color: #34d399; border: 1px solid #059669; }}
        .simulated-badge {{ background: #9a3412; color: #fdba74; border: 1px solid #c2410c; margin-left: 10px; }}

        h2 {{
            color: #60a5fa;
            border-bottom: 1px solid #334155;
            padding-bottom: 8px;
            margin-top: 40px;
            font-size: 20px;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin-bottom: 25px;
        }}
        .metric-card {{
            background: #0f172a;
            border: 1px solid #334155;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 28px;
            font-weight: 700;
            color: #f8fafc;
        }}
        .metric-label {{
            font-size: 12px;
            color: #94a3b8;
            text-transform: uppercase;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
            font-size: 13px;
        }}
        th, td {{
            padding: 10px 12px;
            border: 1px solid #334155;
            text-align: left;
        }}
        th {{
            background-color: #0f172a;
            color: #94a3b8;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 11px;
        }}
        tr:nth-child(even) {{ background-color: #162032; }}

        .finding-card {{
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
        }}
        .finding-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 15px;
        }}
        .finding-header h3 {{
            margin: 0;
            color: #f8fafc;
            font-size: 18px;
        }}
        .finding-id {{
            font-size: 11px;
            color: #94a3b8;
            font-weight: 700;
        }}
        .severity-tag {{
            padding: 6px 12px;
            border-radius: 4px;
            font-weight: 700;
            font-size: 12px;
        }}
        .severity-tag.critical {{ background: #7f1d1d; color: #fca5a5; }}
        .severity-tag.high {{ background: #991b1b; color: #fca5a5; }}
        .severity-tag.medium {{ background: #9a3412; color: #fdba74; }}
        .severity-tag.low {{ background: #854d0e; color: #fef08a; }}
        .severity-tag.informational {{ background: #1e3a8a; color: #93c5fd; }}

        .finding-meta {{
            display: flex;
            gap: 20px;
            font-size: 12px;
            color: #94a3b8;
            margin-bottom: 15px;
            border-bottom: 1px dashed #334155;
            padding-bottom: 10px;
        }}
        .finding-body h4 {{
            margin: 10px 0 5px 0;
            color: #60a5fa;
            font-size: 13px;
        }}
        pre {{
            background: #090d16;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
            color: #38bdf8;
            font-family: 'Courier New', monospace;
            font-size: 12px;
            border: 1px solid #1e293b;
        }}
        
        .ai-box, .ai-analysis-card {{
            background: #111827;
            border: 1px solid #3b82f6;
            border-radius: 8px;
            padding: 20px;
            margin: 15px 0;
        }}
        .ai-badge {{
            display: inline-block;
            background: #1d4ed8;
            color: #ffffff;
            font-size: 10px;
            font-weight: 800;
            padding: 3px 8px;
            border-radius: 4px;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}
        .ai-disclaimer, .disclaimer-text {{
            font-size: 11px;
            color: #94a3b8;
            margin-top: 10px;
        }}
        
        .evidence-block {{
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 15px;
            margin-bottom: 15px;
        }}
        .status-pill {{
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
        }}
        .status-pill.authorized {{ background: #065f46; color: #34d399; }}
        .status-pill.unauthorized {{ background: #991b1b; color: #fca5a5; }}
        .status-pill.completed {{ background: #1e3a8a; color: #93c5fd; }}
        .status-pill.open {{ background: #7f1d1d; color: #fca5a5; }}

        .state-pill.open {{ color: #34d399; font-weight: 700; }}

        .methodology-list ol {{
            padding-left: 20px;
        }}
        .methodology-list li {{
            margin-bottom: 8px;
        }}

        @media print {{
            body {{ background-color: #ffffff; color: #000000; padding: 0; }}
            .report-container {{ border: none; box-shadow: none; max-width: 100%; padding: 0; }}
            th, td {{ border: 1px solid #ccc; color: #000; }}
            th {{ background-color: #f1f5f9; color: #000; }}
            .finding-card, .ai-box, .metric-card {{ background: #f8fafc; border: 1px solid #ccc; color: #000; }}
            pre {{ background: #f1f5f9; color: #000; border: 1px solid #ccc; }}
            .page-break {{ page-break-before: always; }}
        }}
    </style>
</head>
<body>
    <div class="report-container">
        
        <!-- SECTION 1: COVER PAGE -->
        <div class="cover-page">
            <div class="cover-logo">REDOPS AI</div>
            <div class="cover-title">AI-Assisted Penetration Testing & Attack-Surface Analysis Platform</div>
            <div style="font-size: 13px; color: #94a3b8; margin-top: -15px; margin-bottom: 25px; font-weight: 500;">
                AI-Assisted Penetration Testing Report &bull; Developed by Hardeep Singh &bull; 2026
            </div>
            <div class="cover-meta">
                <div><strong>Project:</strong> {proj.name}</div>
                <div><strong>Assessment Name:</strong> Executive Security Assessment</div>
                <div><strong>Lead Developer:</strong> Hardeep Singh (2026)</div>
                <div><strong>Generated Date:</strong> {data['generated_at']}</div>
                <div><strong>Scope Target Count:</strong> {metrics['total_targets']} Host(s)</div>
                <div><strong>Platform Edition:</strong> Authorized Security Lab Edition</div>
            </div>
            <div>
                <span class="badge auth-badge">ENVIRONMENT: AUTHORIZED SECURITY LAB</span>
                {simulated_badge}
            </div>
            {simulated_notice}
        </div>

        <!-- SECTION 2: EXECUTIVE SUMMARY -->
        <div class="section">
            <h2>2. Executive Summary</h2>
            <p>
                This security assessment report summarizes findings identified during an authorized laboratory evaluation of project 
                <strong>{proj.name}</strong>. A total of <strong>{metrics['total_targets']} target host(s)</strong> and 
                <strong>{metrics['total_ports']} active service(s)</strong> were evaluated, yielding 
                <strong>{metrics['total_findings']} security finding(s)</strong>.
            </p>
            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-value">{metrics['total_targets']}</div>
                    <div class="metric-label">Targets</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{metrics['total_ports']}</div>
                    <div class="metric-label">Services</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{metrics['total_findings']}</div>
                    <div class="metric-label">Total Findings</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value" style="color: #ef4444;">{metrics['highest_risk_score']}</div>
                    <div class="metric-label">Highest Risk Score</div>
                </div>
            </div>
            {ai_summary_section}
        </div>

        <!-- SECTION 3: ASSESSMENT SCOPE -->
        <div class="section">
            <h2>3. Assessment Scope</h2>
            <p>
                Testing was performed only against targets explicitly designated as authorized security-lab targets.
            </p>
            <p><strong>Environment:</strong> Authorized Security Lab</p>
            <p><strong>Assessment Date:</strong> {data['generated_at']}</p>
        </div>

        <!-- SECTION 4: METHODOLOGY -->
        <div class="section">
            <h2>4. Methodology</h2>
            <div class="methodology-list">
                <p>The assessment followed RedOps AI's standard 10-phase cybersecurity assessment workflow:</p>
                <ol>
                    <li><strong>Target identification:</strong> Scope definition and host validation.</li>
                    <li><strong>Authorization verification:</strong> Ensuring lab environment confirmation.</li>
                    <li><strong>Reconnaissance:</strong> Port scanning and active host discovery.</li>
                    <li><strong>Service discovery:</strong> Service protocol, product, and version detection.</li>
                    <li><strong>Finding analysis:</strong> Correlation against security rule definitions.</li>
                    <li><strong>Risk prioritization:</strong> Calculation of multi-factor risk scores.</li>
                    <li><strong>Human verification:</strong> Security analyst review of findings.</li>
                    <li><strong>AI-assisted interpretation:</strong> AI insight generation for impact and remediation.</li>
                    <li><strong>Attack-surface visualization:</strong> Graph topology modeling of asset exposures.</li>
                    <li><strong>Reporting:</strong> Executive and technical report synthesis.</li>
                </ol>
                <p><strong>Important Guarantee:</strong> <em>The platform does not automatically exploit targets.</em></p>
            </div>
        </div>

        <!-- SECTION 5: TARGET OVERVIEW -->
        <div class="section">
            <h2>5. Target Overview</h2>
            <table>
                <thead>
                    <tr>
                        <th>Target Host</th>
                        <th>Type</th>
                        <th>Authorization Status</th>
                        <th>Description</th>
                        <th>Open Ports</th>
                        <th>Findings</th>
                        <th>Risk Score</th>
                    </tr>
                </thead>
                <tbody>
                    {target_rows}
                </tbody>
            </table>
        </div>

        <!-- SECTION 6: ATTACK SURFACE SUMMARY -->
        <div class="section">
            <h2>6. Attack Surface Summary</h2>
            <p>
                The attack surface is visually mapped across <strong>{metrics['total_targets']} target host(s)</strong>, 
                <strong>{metrics['total_ports']} service node(s)</strong>, and <strong>{metrics['total_findings']} security finding node(s)</strong>.
                Potential risk paths emphasize entry points leading directly to high-risk services.
            </p>
        </div>

        <!-- SECTION 7: RECONNAISSANCE RESULTS -->
        <div class="section">
            <h2>7. Reconnaissance Results</h2>
            <h3>Scan History</h3>
            <table>
                <thead>
                    <tr>
                        <th>Execution Date</th>
                        <th>Target Host</th>
                        <th>Scan Type</th>
                        <th>Status</th>
                        <th>Duration</th>
                    </tr>
                </thead>
                <tbody>
                    {scan_rows}
                </tbody>
            </table>

            <h3>Discovered Services (Scanner-Derived Information)</h3>
            <table>
                <thead>
                    <tr>
                        <th>Target</th>
                        <th>Port / Protocol</th>
                        <th>State</th>
                        <th>Service</th>
                        <th>Product</th>
                        <th>Version</th>
                    </tr>
                </thead>
                <tbody>
                    {service_rows}
                </tbody>
            </table>
        </div>

        <!-- SECTION 8: SECURITY FINDINGS -->
        <div class="section">
            <h2>8. Security Findings</h2>
            {finding_cards}
        </div>

        <!-- SECTION 9: RISK ASSESSMENT -->
        <div class="section">
            <h2>9. Risk Assessment Methodology</h2>
            <p>
                RedOps AI evaluates risk using a composite formula incorporating severity, service criticality, exposure rating, and detector confidence.
            </p>
            <p class="disclaimer-text">
                <em>Note: This is an internal RedOps AI prioritization score and is not an official CVSS score.</em>
            </p>
        </div>

        <!-- SECTION 10: MITRE ATT&CK MAPPING -->
        <div class="section">
            <h2>10. MITRE ATT&CK Mapping</h2>
            <p><em>"Relevant ATT&CK Technique — mapping indicates architectural relevance, not proof of execution."</em></p>
            <table>
                <thead>
                    <tr>
                        <th>Technique ID</th>
                        <th>Technique Name</th>
                        <th>Tactic</th>
                        <th>Related Finding</th>
                        <th>Source</th>
                        <th>Confidence</th>
                        <th>Rationale</th>
                    </tr>
                </thead>
                <tbody>
                    {mitre_rows}
                </tbody>
            </table>
        </div>

        <!-- SECTION 11: AI-ASSISTED ANALYSIS -->
        <div class="section">
            <h2>11. AI-Assisted Analysis</h2>
            {ai_cards}
        </div>

        <!-- SECTION 12: EVIDENCE -->
        <div class="section">
            <h2>12. Evidence & Logs</h2>
            {evidence_rows}
        </div>

        <!-- SECTION 13: RECOMMENDATIONS -->
        <div class="section">
            <h2>13. Recommendations</h2>
            <ul>
                <li><strong>Immediate Priority:</strong> Address all Critical & High severity vulnerabilities (e.g., exposed admin interfaces, weak default credentials).</li>
                <li><strong>High Priority:</strong> Patch outdated service versions (OpenSSH, Nginx, SMB).</li>
                <li><strong>Medium Priority:</strong> Implement strict network segmentation and firewall filter rules.</li>
                <li><strong>Long Term:</strong> Establish routine vulnerability scanning and automated patch management.</li>
            </ul>
        </div>

        <!-- SECTION 14: PRIORITIZED REMEDIATION PLAN -->
        <div class="section">
            <h2>14. Prioritized Remediation Plan</h2>
            <table>
                <thead>
                    <tr>
                        <th>Priority</th>
                        <th>Finding Title</th>
                        <th>Risk Score</th>
                        <th>Recommended Action</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {remediation_rows}
                </tbody>
            </table>
        </div>

        <!-- SECTION 15: LIMITATIONS -->
        <div class="section">
            <h2>15. Limitations</h2>
            <ul>
                <li>Assessment was limited strictly to designated authorized security lab targets.</li>
                <li>Reconnaissance results do not prove exploitability.</li>
                <li>Service and version detection may be incomplete based on network filtering.</li>
                <li>AI-generated analysis may contain errors and requires human validation.</li>
                <li>Human security analyst verification is mandatory before applying changes.</li>
                <li>MITRE ATT&CK mappings represent technical relevance rather than confirmed exploitation.</li>
                <li>The RedOps AI project is an educational security demonstration platform.</li>
            </ul>
        </div>

        <!-- SECTION 16: CONCLUSION -->
        <div class="section">
            <h2>16. Conclusion</h2>
            <p>
                The security posture evaluation for <strong>{proj.name}</strong> successfully cataloged assets, correlated vulnerability rules, 
                mapped relevant MITRE techniques, and synthesized actionable remediation guidance. Continuous monitoring and patch application remain vital.
            </p>
        </div>

        <div style="text-align: center; font-size: 11px; color: #64748b; margin-top: 30px; padding-top: 15px; border-top: 1px solid #334155; font-family: monospace;">
            &copy; 2026 Hardeep Singh &mdash; REDOPS AI &bull; AI-Assisted Penetration Testing &amp; Attack-Surface Analysis Platform
        </div>

    </div>
</body>
</html>"""
        return html_doc

    @staticmethod
    def generate_pdf_report(project_id: int, db: Session) -> bytes:
        data = ReportService.collect_report_data(project_id, db)
        proj = data["project"]
        metrics = data["metrics"]
        targets = data["targets"]
        scans = data["scans"]
        ports = data["ports"]
        findings = data["findings"]
        evidences = data["evidences"]
        ai_analyses = data["ai_analyses"]
        techniques = data["finding_techniques"]

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54,
            title="RedOps AI — Security Assessment Report",
            author="Hardeep Singh",
            subject="AI-Assisted Penetration Testing & Attack-Surface Analysis Platform"
        )

        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            "CoverTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=32,
            textColor=colors.HexColor("#3b82f6"),
            alignment=1, # Center
            spaceAfter=12
        )

        subtitle_style = ParagraphStyle(
            "CoverSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#1e293b"),
            alignment=1,
            spaceAfter=15
        )

        dev_credit_style = ParagraphStyle(
            "CoverDevCredit",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#64748b"),
            alignment=1,
            spaceAfter=25
        )

        h2_style = ParagraphStyle(
            "SectionH2",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#1e3a8a"),
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True
        )

        body_style = ParagraphStyle(
            "ReportBody",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#334155"),
            spaceAfter=8
        )

        meta_style = ParagraphStyle(
            "MetaText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#475569")
        )

        code_style = ParagraphStyle(
            "CodeExcerpt",
            parent=styles["Normal"],
            fontName="Courier",
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#0284c7"),
            spaceAfter=6
        )

        story = []

        # COVER PAGE
        story.append(Spacer(1, 30))
        story.append(Paragraph("REDOPS AI", title_style))
        story.append(Paragraph("AI-ASSISTED PENETRATION TESTING & ATTACK-SURFACE ANALYSIS PLATFORM", subtitle_style))
        story.append(Paragraph("Developed by Hardeep Singh — 2026", dev_credit_style))
        story.append(Spacer(1, 10))

        has_simulated = metrics["is_simulated"] or any("SIMULATED" in (t.description or "") or "203.0.113." in t.host for t in targets)
        meta_table_data = [
            [Paragraph("<b>Project:</b>", meta_style), Paragraph(proj.name, meta_style)],
            [Paragraph("<b>Assessment:</b>", meta_style), Paragraph("Executive Security Assessment", meta_style)],
            [Paragraph("<b>Lead Developer:</b>", meta_style), Paragraph("Hardeep Singh (2026)", meta_style)],
            [Paragraph("<b>Date:</b>", meta_style), Paragraph(data["generated_at"], meta_style)],
            [Paragraph("<b>Environment:</b>", meta_style), Paragraph("AUTHORIZED SECURITY LAB", meta_style)],
            [Paragraph("<b>Lab Data Type:</b>", meta_style), Paragraph("SIMULATED LAB DATA" if has_simulated else "Live Scan Data", meta_style)],
        ]
        meta_table = Table(meta_table_data, colWidths=[120, 300])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(meta_table)
        if has_simulated:
            story.append(Spacer(1, 15))
            sim_notice_style = ParagraphStyle(
                "PDFSimNotice",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=9,
                leading=13,
                textColor=colors.HexColor("#c2410c"),
                alignment=1
            )
            story.append(Paragraph("SIMULATED DEMONSTRATION DATA — This assessment does not represent a real Internet host or real security findings.", sim_notice_style))
        story.append(PageBreak())

        # 2. EXECUTIVE SUMMARY
        story.append(Paragraph("2. Executive Summary", h2_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3b82f6"), spaceAfter=10))
        exec_text = f"""
        This security assessment report summarizes findings identified during an authorized laboratory evaluation of project 
        <b>{proj.name}</b>. A total of <b>{metrics['total_targets']} target host(s)</b> and 
        <b>{metrics['total_ports']} active service(s)</b> were evaluated, yielding 
        <b>{metrics['total_findings']} security finding(s)</b> with an overall risk score of <b>{metrics['overall_risk_score']} / 100</b>.
        """
        story.append(Paragraph(exec_text, body_style))

        # Metrics Table
        metrics_table_data = [
            ["Total Targets", "Active Services", "Total Findings", "Highest Risk"],
            [str(metrics['total_targets']), str(metrics['total_ports']), str(metrics['total_findings']), f"{metrics['highest_risk_score']} / 100"]
        ]
        m_table = Table(metrics_table_data, colWidths=[120, 120, 120, 120])
        m_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('BOTTOMPADDING', (0,0), (-1,0), 6),
            ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#f1f5f9")),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(m_table)
        story.append(Spacer(1, 15))

        # 3. SCOPE
        story.append(Paragraph("3. Assessment Scope", h2_style))
        story.append(Paragraph("Testing was performed only against targets explicitly designated as authorized security-lab targets.", body_style))
        story.append(Spacer(1, 10))

        # 4. METHODOLOGY
        story.append(Paragraph("4. Methodology", h2_style))
        method_text = """
        1. Target identification & authorization verification.<br/>
        2. Reconnaissance & active service discovery.<br/>
        3. Finding correlation & risk prioritization.<br/>
        4. Human analyst verification & AI-assisted interpretation.<br/>
        5. Attack-surface graph topology modeling & report generation.<br/>
        <b>Note: The platform does not automatically exploit targets.</b>
        """
        story.append(Paragraph(method_text, body_style))
        story.append(Spacer(1, 10))

        # 5. TARGET OVERVIEW
        story.append(Paragraph("5. Target Overview", h2_style))
        t_table_data = [["Target Host", "Type", "Status", "Open Ports", "Findings", "Risk Score"]]
        if targets:
            for t in targets:
                t_ports = [p for p in ports if p.target_id == t.id]
                t_finds = [f for f in findings if f.target_id == t.id]
                t_risk = round(sum(f.risk_score for f in t_finds) / max(len(t_finds), 1), 1) if t_finds else 0.0
                t_table_data.append([
                    t.host, t.target_type, "Authorized" if t.authorized else "Incomplete",
                    str(len(t_ports)), str(len(t_finds)), f"{t_risk} / 100"
                ])
        else:
            t_table_data.append(["Not available.", "-", "-", "-", "-", "-"])

        t_table = Table(t_table_data, colWidths=[100, 70, 70, 70, 70, 85])
        t_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#94a3b8")),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t_table)
        story.append(Spacer(1, 15))

        # 8. FINDINGS
        story.append(Paragraph("8. Security Findings", h2_style))
        if findings:
            for f in findings:
                f_title = f"Finding #{f.id}: {f.title} ({f.severity.upper()} — Risk: {f.risk_score}/100)"
                story.append(Paragraph(f"<b>{f_title}</b>", ParagraphStyle("FHead", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#b91c1c"))))
                story.append(Paragraph(f"<b>Description:</b> {mask_secrets(f.description)}", body_style))
                story.append(Paragraph(f"<b>Observed Evidence:</b>", body_style))
                story.append(Paragraph(mask_secrets(f.evidence or 'Not available.'), code_style))
                story.append(Paragraph(f"<b>Recommendation:</b> {mask_secrets(f.recommendation or 'Not available.')}", body_style))
                story.append(Spacer(1, 10))
        else:
            story.append(Paragraph("Not available. No findings.", body_style))

        # 10. MITRE ATT&CK
        story.append(Paragraph("10. MITRE ATT&CK Mapping", h2_style))
        story.append(Paragraph("<i>Relevant ATT&CK Technique — mapping indicates architectural relevance, not proof of execution.</i>", meta_style))
        m_table_data = [["Technique ID", "Name", "Tactic", "Mapping Source", "Confidence"]]
        if techniques:
            for m in techniques:
                tech = m.technique
                m_table_data.append([
                    tech.technique_id if tech else "T1046",
                    tech.name if tech else "Discovery",
                    tech.tactic if tech else "Reconnaissance",
                    m.mapping_source,
                    m.confidence
                ])
        else:
            m_table_data.append(["Not available.", "-", "-", "-", "-"])

        mit_table = Table(m_table_data, colWidths=[80, 150, 100, 80, 75])
        mit_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#94a3b8")),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(mit_table)
        story.append(Spacer(1, 15))

        # 11. AI ANALYSIS & REAL-WORLD CONTEXT
        story.append(Paragraph("11. Real-World Context & Storytelling Analysis", h2_style))
        if ai_analyses:
            for ai in ai_analyses:
                f_item = next((f for f in findings if f.id == ai.finding_id), None)
                f_title = f_item.title if f_item else f"Finding #{ai.finding_id}"
                story_text = ai.real_world_example or "Consider a generic organization where exposed services allow unauthenticated service exploration."
                observed_text = ai.observed_fact or (f_item.evidence if f_item else "Network port enumeration observation.")
                scenario_text = ai.hypothetical_attack_scenario or "An attacker could investigate the exposed port and search for unpatched software weaknesses."
                biz_impact_text = ai.business_impact or ai.impact
                not_proven_text = ai.what_was_not_proven or "This assessment did NOT demonstrate successful exploitation or credential theft."

                story.append(Paragraph(f"<b>Finding: {f_title}</b>", ParagraphStyle("AIHead", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#1e3a8a"))))
                story.append(Paragraph(f"<b>What We Observed:</b> {mask_secrets(observed_text)}", body_style))
                story.append(Paragraph(f"<b>Real-World Story Example:</b> <i>{mask_secrets(story_text)}</i>", body_style))
                story.append(Paragraph(f"<b>Hypothetical Attack Scenario:</b> {mask_secrets(scenario_text)}", body_style))
                story.append(Paragraph(f"<b>Business Impact:</b> {mask_secrets(biz_impact_text)}", body_style))
                story.append(Paragraph(f"<b>What Was NOT Proven:</b> {mask_secrets(not_proven_text)}", ParagraphStyle("NotProv", parent=body_style, textColor=colors.HexColor("#15803d"))))
                story.append(Paragraph(f"<b>Recommendation:</b> {mask_secrets(ai.recommendation)}", body_style))
                story.append(Spacer(1, 10))
        else:
            story.append(Paragraph("Not available. No AI storytelling analyses saved.", body_style))
        story.append(Spacer(1, 15))

        # 15. LIMITATIONS
        story.append(Paragraph("15. Assessment Limitations", h2_style))
        lim_text = """
        • Assessment was limited to authorized lab targets.<br/>
        • Reconnaissance does not prove exploitability.<br/>
        • Service/version detection may be incomplete.<br/>
        • AI-generated analysis requires human verification.<br/>
        • MITRE mappings represent relevance rather than confirmed execution.<br/>
        • The project is an educational security demonstration platform.
        """
        story.append(Paragraph(lim_text, body_style))

        # Build document with custom two-pass NumberedCanvas
        doc.build(story, canvasmaker=NumberedCanvas)
        return buffer.getvalue()
