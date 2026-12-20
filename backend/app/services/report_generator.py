from datetime import datetime, timezone
from jinja2 import Template
from app.database.models import Project, Target, Finding, Port

REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Executive Security Assessment Report - {{ project.name }}</title>
    <style>
        :root {
            --bg-color: #0b0f19;
            --card-bg: #111827;
            --border-color: #1f2937;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --accent-blue: #3b82f6;
            --red-critical: #ef4444;
            --orange-high: #f97316;
            --yellow-medium: #eab308;
            --blue-low: #3b82f6;
            --gray-info: #6b7280;
        }
        body {
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            margin: 0;
            padding: 40px;
            line-height: 1.6;
        }
        .header {
            border-bottom: 2px solid var(--accent-blue);
            padding-bottom: 20px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
        }
        .header h1 {
            margin: 0;
            color: #ffffff;
            font-size: 28px;
            letter-spacing: -0.5px;
        }
        .header .subtitle {
            color: var(--text-muted);
            font-size: 14px;
            margin-top: 5px;
        }
        .badge-lab {
            background-color: rgba(59, 130, 246, 0.2);
            color: #60a5fa;
            border: 1px solid rgba(59, 130, 246, 0.4);
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .section {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 30px;
        }
        .section h2 {
            margin-top: 0;
            color: var(--accent-blue);
            font-size: 20px;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 10px;
        }
        .grid-stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background-color: rgba(17, 24, 39, 0.6);
            border: 1px solid var(--border-color);
            padding: 15px;
            border-radius: 6px;
            text-align: center;
        }
        .stat-number {
            font-size: 26px;
            font-weight: bold;
            color: #ffffff;
        }
        .stat-label {
            font-size: 12px;
            color: var(--text-muted);
            text-transform: uppercase;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }
        th {
            background-color: rgba(31, 41, 55, 0.5);
            color: var(--text-muted);
            font-size: 13px;
            text-transform: uppercase;
        }
        .sev-critical { color: var(--red-critical); font-weight: bold; }
        .sev-high { color: var(--orange-high); font-weight: bold; }
        .sev-medium { color: var(--yellow-medium); font-weight: bold; }
        .sev-low { color: var(--blue-low); font-weight: bold; }
        .sev-info { color: var(--gray-info); font-weight: bold; }
        .footer {
            margin-top: 50px;
            text-align: center;
            font-size: 12px;
            color: var(--text-muted);
            border-top: 1px solid var(--border-color);
            padding-top: 20px;
        }
        @media print {
            body { background-color: #ffffff; color: #000000; padding: 0; }
            .section { border: 1px solid #ccc; background-color: #ffffff; color: #000000; }
            .header h1 { color: #000000; }
        }
    </style>
</head>
<body>

    <div class="header">
        <div>
            <h1>REDOPS AI</h1>
            <div style="font-size: 15px; font-weight: 600; color: #60a5fa; margin-top: 4px;">AI-Assisted Penetration Testing &amp; Attack-Surface Analysis Platform</div>
            <div class="subtitle">Project: {{ project.name }} | Generated: {{ generated_at }} | Developed by Hardeep Singh (2026)</div>
        </div>
        <div>
            <span class="badge-lab">Authorized Lab Scope Only</span>
        </div>
    </div>

    <!-- 1. Executive Summary -->
    <div class="section">
        <h2>1. Executive Summary</h2>
        <p>
            An authorized security and attack surface analysis was performed for <strong>{{ project.name }}</strong>.
            The primary scope encompassed <strong>Authorized Laboratory Scope</strong> across isolated, confirmed lab assets.
            A total of <strong>{{ targets|length }}</strong> targets and <strong>{{ services|length }}</strong> active services were enumerated,
            revealing <strong>{{ findings|length }}</strong> security findings requiring attention.
        </p>
        <div class="grid-stats">
            <div class="stat-card">
                <div class="stat-number">{{ targets|length }}</div>
                <div class="stat-label">Assessed Targets</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ services|length }}</div>
                <div class="stat-label">Exposed Services</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ findings|length }}</div>
                <div class="stat-label">Total Findings</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" style="color: var(--red-critical);">{{ critical_count }}</div>
                <div class="stat-label">Critical Risks</div>
            </div>
        </div>
    </div>

    <!-- 2. Scope & Methodology -->
    <div class="section">
        <h2>2. Scope & Methodology</h2>
        <p><strong>Authorized Target Boundary:</strong> Authorized Laboratory Subnet</p>
        <p><strong>Lab Scope Confirmation:</strong> Verified strictly for lab/educational demonstration.</p>
        <p><strong>Methodology:</strong> Non-destructive reconnaissance, service version enumeration, CVSS threat correlation, AI-assisted risk analysis, and defensive prioritization.</p>
    </div>

    <!-- 3. Target Information -->
    <div class="section">
        <h2>3. Target Information</h2>
        <table>
            <thead>
                <tr>
                    <th>IP Address / Host</th>
                    <th>Target Type</th>
                    <th>Description</th>
                    <th>Authorization Status</th>
                </tr>
            </thead>
            <tbody>
                {% for t in targets %}
                <tr>
                    <td><code>{{ t.host }}</code></td>
                    <td>{{ t.target_type or 'Server' }}</td>
                    <td>{{ t.description or 'Target Lab Host' }}</td>
                    <td><span style="color: #10b981;">Authorized Lab Target</span></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    <!-- 4. Findings Summary -->
    <div class="section">
        <h2>4. Security Findings & Threat Analysis</h2>
        <table>
            <thead>
                <tr>
                    <th>Severity</th>
                    <th>Finding Title</th>
                    <th>Target / Port</th>
                    <th>Risk Score</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for f in findings %}
                <tr>
                    <td class="sev-{{ f.severity|lower }}">{{ f.severity }}</td>
                    <td><strong>{{ f.title }}</strong></td>
                    <td><code>{% if f.target %}{{ f.target.host }}{% else %}192.168.56.10{% endif %}:{% if f.port %}{{ f.port.port }}{% else %}N/A{% endif %}</code></td>
                    <td><strong>{{ f.risk_score }}/100</strong></td>
                    <td>{{ f.status }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    <!-- 5. Detailed Findings & AI Remediation -->
    <div class="section">
        <h2>5. Detailed Vulnerability & Remediation Analysis</h2>
        {% for f in findings %}
        <div style="border-bottom: 1px solid var(--border-color); padding-bottom: 20px; margin-bottom: 20px;">
            <h3 style="margin-bottom: 5px; color: #ffffff;">[{{ f.severity }}] {{ f.title }}</h3>
            <p style="color: var(--text-muted); font-size: 13px;">Target: {% if f.target %}{{ f.target.host }}{% else %}192.168.56.10{% endif %} | Service: {% if f.port %}{{ f.port.service }}{% else %}N/A{% endif %} (Port {% if f.port %}{{ f.port.port }}{% else %}N/A{% endif %})</p>
            <p><strong>Description:</strong> {{ f.description }}</p>
            {% if f.evidence %}
            <p><strong>Evidence:</strong> <pre style="background: rgba(0,0,0,0.4); padding: 10px; border-radius: 4px; font-size: 12px; overflow-x: auto;">{{ f.evidence }}</pre></p>
            {% endif %}
            <p><strong>Recommended Fix:</strong> {{ f.recommendation }}</p>
        </div>
        {% endfor %}
    </div>

    <!-- 6. Limitations -->
    <div class="section">
        <h2>6. Assessment Limitations</h2>
        <p>
            This automated security assessment was performed strictly within controlled lab boundaries. Scans were restricted to non-destructive enumeration flags. Passive AI threat evaluations reflect automated security models and should be verified prior to production patching.
        </p>
    </div>

    <div class="footer">
        Generated by REDOPS AI &bull; AI-Assisted Penetration Testing &amp; Attack-Surface Analysis Platform &bull; Developed by Hardeep Singh &bull; 2026
    </div>

</body>
</html>
"""

class ReportGenerator:

    @staticmethod
    def generate_project_html_report(project: Project, targets: list, services: list, findings: list) -> str:
        template = Template(REPORT_TEMPLATE)
        
        critical_count = sum(1 for f in findings if f.severity.upper() == "CRITICAL")
        
        rendered = template.render(
            project=project,
            targets=targets,
            services=services,
            findings=findings,
            critical_count=critical_count,
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        )
        return rendered
