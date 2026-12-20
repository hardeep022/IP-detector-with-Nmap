import pytest
import asyncio
from app.services.ai.mock_provider import MockAIProvider
from app.services.ai.schemas import AIAnalysisSchema
from app.database.models import Finding, AIAnalysis, Target, Project, Port
from app.services.report_service import ReportService
from app.services.seed_data import seed_initial_data
from app.database.session import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def test_storytelling_ai_distinct_scenarios():
    provider = MockAIProvider()

    async def _run():
        # 1. HTTP Finding Test
        http_analysis = await provider.analyze_finding(
            project_name="College Cybersecurity Lab",
            target_host="203.0.113.10",
            target_type="External Web Server",
            title="HTTP Service Exposed",
            description="Cleartext HTTP service detected",
            severity="Informational",
            risk_score=52.5,
            confidence="High",
            port_str="80/http",
            evidence="Port 80/tcp open http",
            rule_id="REDOPS-WEB-001"
        )

        # 2. SMB Finding Test
        smb_analysis = await provider.analyze_finding(
            project_name="College Cybersecurity Lab",
            target_host="192.168.56.10",
            target_type="Windows Server",
            title="Exposed Remote Administration Service (SMBv1)",
            description="Legacy SMB service detected",
            severity="Critical",
            risk_score=94.5,
            confidence="High",
            port_str="445/microsoft-ds",
            evidence="Port 445/tcp open microsoft-ds",
            rule_id="REDOPS-SMB-001"
        )

        # 3. RDP Finding Test
        rdp_analysis = await provider.analyze_finding(
            project_name="College Cybersecurity Lab",
            target_host="192.168.56.10",
            target_type="Windows Server",
            title="Exposed Remote Desktop Protocol (RDP)",
            description="Remote desktop service listening",
            severity="High",
            risk_score=85.0,
            confidence="High",
            port_str="3389/ms-wbt-server",
            evidence="Port 3389/tcp open ms-wbt-server",
            rule_id="REDOPS-RDP-001"
        )

        # Verify that each finding generated a different story
        assert http_analysis.real_world_example != smb_analysis.real_world_example
        assert smb_analysis.real_world_example != rdp_analysis.real_world_example
        assert "retail" in http_analysis.real_world_example.lower() or "website" in http_analysis.real_world_example.lower()
        assert "clinic" in smb_analysis.real_world_example.lower() or "health" in smb_analysis.real_world_example.lower() or "share" in smb_analysis.real_world_example.lower()
        assert "logistics" in rdp_analysis.real_world_example.lower() or "warehouse" in rdp_analysis.real_world_example.lower() or "remote" in rdp_analysis.real_world_example.lower()

        # Verify observed fact is grounded in port data
        assert "80" in http_analysis.observed_fact
        assert "445" in smb_analysis.observed_fact
        assert "3389" in rdp_analysis.observed_fact

        # Verify hypothetical language ("could", "might", "potentially")
        for res in [http_analysis, smb_analysis, rdp_analysis]:
            scenario_lower = res.hypothetical_attack_scenario.lower()
            assert any(word in scenario_lower for word in ["could", "might", "potentially", "if"])
            # Verify no weaponized exploit instructions
            assert "payload" not in scenario_lower
            assert "metasploit" not in scenario_lower
            assert "shellcode" not in scenario_lower

        # Verify mandatory 'what was not proven' section
        for res in [http_analysis, smb_analysis, rdp_analysis]:
            assert res.what_was_not_proven != ""
            assert "not" in res.what_was_not_proven.lower()

    asyncio.run(_run())

def test_storytelling_report_generation():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    try:
        seed_initial_data(db)
        project = db.query(Project).first()
        assert project is not None

        # Generate HTML report (project_id, db)
        html_content = ReportService.generate_html_report(project.id, db)
        assert "AI-GENERATED STORYTELLING ANALYSIS" in html_content or "Real-World Story Example" in html_content

        # Generate PDF report (project_id, db)
        pdf_bytes = ReportService.generate_pdf_report(project.id, db)
        assert len(pdf_bytes) > 1000
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
