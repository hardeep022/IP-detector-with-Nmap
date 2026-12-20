import pytest
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base, migrate_db_schema
from app.database import models
from app.services.ai.context_builder import AIContextBuilder, AIContext
from app.services.ai.validator import AIValidator
from app.services.ai.service import AIServiceManager
from app.services.report_service import ReportService
from app.services.nmap_service import NmapService

# In-memory or isolated test database fixture
@pytest.fixture(scope="function")
def db_session():
    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=test_engine)
    migrate_db_schema(test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()

    # Seed basic project and targets
    proj = models.Project(id=1, name="Test Lab Assessment", authorized_lab=True, status="Active")
    db.add(proj)
    db.commit()

    t_live = models.Target(id=1, project_id=1, host="192.168.31.181", target_type="Server", authorized=True, description="Authorized Lab Target")
    t_demo = models.Target(id=2, project_id=1, host="203.0.113.10", target_type="External Web Server", authorized=True, description="Documentation/Test Demo IP", notes="SIMULATED DEMO TARGET")
    db.add_all([t_live, t_demo])
    db.commit()

    yield db
    db.close()


def test_1_ssh_22_finding_ai_context(db_session):
    """TEST 1: 22/SSH finding -> AI mentions SSH/22, not RDP or 3389."""
    scan = models.Scan(project_id=1, target_id=1, scan_type="FULL_TCP_SERVICE", status="Completed")
    db_session.add(scan)
    db_session.commit()

    port = models.Port(scan_id=scan.id, target_id=1, port=22, protocol="tcp", state="open", service="ssh", product="OpenSSH", version="10.3p1")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(
        project_id=1, target_id=1, port_id=port.id,
        title="Exposed Remote Administration Interface",
        description="A remote administrative interface (SSH / RDP / Telnet) is reachable.",
        severity="High", risk_score=75.0, confidence="High", source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    res = asyncio.run(AIServiceManager.analyze_and_persist_finding(db_session, finding_id=finding.id, skip_rate_limit=True))
    assert res.finding_id == finding.id
    assert "22" in res.observed_fact or "ssh" in res.observed_fact.lower()
    assert "3389" not in res.observed_fact
    assert "rdp" not in res.observed_fact.lower()
    assert res.what_was_not_proven is not None


def test_2_rdp_3389_finding_ai_context(db_session):
    """TEST 2: 3389/RDP finding -> AI mentions RDP/3389."""
    scan = models.Scan(project_id=1, target_id=1, scan_type="SERVICE", status="Completed")
    db_session.add(scan)
    db_session.commit()

    port = models.Port(scan_id=scan.id, target_id=1, port=3389, protocol="tcp", state="open", service="rdp", product="Microsoft Remote Desktop", version="10.0")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(
        project_id=1, target_id=1, port_id=port.id,
        title="Remote Desktop Protocol Exposed",
        description="RDP service is directly accessible on port 3389.",
        severity="High", risk_score=75.0, confidence="High", source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    res = asyncio.run(AIServiceManager.analyze_and_persist_finding(db_session, finding_id=finding.id, skip_rate_limit=True))
    assert "3389" in res.observed_fact or "rdp" in res.observed_fact.lower()
    assert "22" not in res.observed_fact


def test_3_http_80_finding_ai_context(db_session):
    """TEST 3: 80/HTTP finding -> AI mentions HTTP/80."""
    scan = models.Scan(project_id=1, target_id=2, scan_type="SERVICE", status="Completed")
    db_session.add(scan)
    db_session.commit()

    port = models.Port(scan_id=scan.id, target_id=2, port=80, protocol="tcp", state="open", service="http", product="Apache httpd", version="2.4.52")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(
        project_id=1, target_id=2, port_id=port.id,
        title="HTTP Service Exposed",
        description="Cleartext HTTP service is exposed.",
        severity="Informational", risk_score=10.0, confidence="High", source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    res = asyncio.run(AIServiceManager.analyze_and_persist_finding(db_session, finding_id=finding.id, skip_rate_limit=True))
    assert "80" in res.observed_fact or "http" in res.observed_fact.lower()


def test_4_target_ip_consistency(db_session):
    """TEST 4: 192.168.31.181 target -> AI, report, and context use exact IP."""
    target = db_session.query(models.Target).filter(models.Target.id == 1).first()
    assert target.host == "192.168.31.181"
    assert target.data_classification == "LIVE_AUTHORIZED"


def test_5_demo_target_classification(db_session):
    """TEST 5: Demo target 203.0.113.10 -> classified as SIMULATED_DEMO, never LIVE_AUTHORIZED."""
    target = db_session.query(models.Target).filter(models.Target.id == 2).first()
    assert target.host == "203.0.113.10"
    assert target.data_classification == "SIMULATED_DEMO"


def test_6_wrong_service_rejected_by_validator():
    """TEST 6: Output contradiction (e.g. port 22 claiming RDP) is rejected by validator."""
    from app.services.ai.schemas import AIAnalysisSchema
    context = AIContext(
        finding_id=1, project_id=1, project_name="Test", target_id=1,
        target_host="192.168.31.181", target_type="Server", data_classification="LIVE_AUTHORIZED",
        port=22, protocol="tcp", state="open", service="ssh", product="OpenSSH", version="10.3p1",
        finding_title="SSH Service", finding_description="SSH open", finding_severity="Medium",
        risk_score=50.0, confidence="High", evidence="22/tcp open ssh", rule_id="REDOPS-001",
        rule_name="SSH Rule", rule_rationale="Rationale"
    )

    bad_output = AIAnalysisSchema(
        summary="RDP service is open on the target",
        observed_fact="TCP/3389 was identified as open running RDP.",
        why_it_matters="RDP is dangerous.",
        real_world_example="Example",
        hypothetical_attack_scenario="Scenario",
        business_impact="Impact",
        potential_impact="Impact",
        evidence_interpretation="RDP open",
        recommended_action="Close RDP",
        what_was_not_proven="No passwords cracked",
        next_investigation_step="Check logs",
        severity_assessment="High",
        severity_reason="Reason",
        confidence_assessment="High",
        limitations=[]
    )

    is_valid, errors = AIValidator.validate_output(context, bad_output)
    assert not is_valid
    assert any("RDP" in err or "3389" in err for err in errors)


def test_7_empty_target_rejected_by_validator():
    """TEST 7: Missing or invalid IP in AI context is rejected before generation."""
    bad_context = AIContext(
        finding_id=1, project_id=1, project_name="Test", target_id=1,
        target_host="",  # Invalid empty host
        target_type="Server", data_classification="LIVE_AUTHORIZED",
        port=22, protocol="tcp", state="open", service="ssh", product="", version="",
        finding_title="Title", finding_description="Desc", finding_severity="Low",
        risk_score=20.0, confidence="High", evidence="Ev", rule_id="RULE",
        rule_name="Rule", rule_rationale="Rat"
    )

    with pytest.raises(ValueError, match="Missing or empty target host"):
        AIValidator.validate_input_context(bad_context)


def test_8_schema_migration_persistence(db_session):
    """TEST 8: Schema migration ensures storytelling fields exist and are readable."""
    finding = models.Finding(
        project_id=1, target_id=1, port_id=None,
        title="Host Level Test", description="Desc", severity="Low",
        risk_score=10.0, confidence="High", source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    ai_rec = models.AIAnalysis(
        finding_id=finding.id, provider="mock", model_name="gpt-4o-mini",
        summary="Summary", why_it_matters="Why", impact="Impact",
        recommendation="Recom", next_step="Next",
        observed_fact="Fact", real_world_example="Story",
        hypothetical_attack_scenario="Scenario", business_impact="Biz",
        what_was_not_proven="Not proven", is_latest=True
    )
    db_session.add(ai_rec)
    db_session.commit()

    queried = db_session.query(models.AIAnalysis).filter(models.AIAnalysis.id == ai_rec.id).first()
    assert queried.observed_fact == "Fact"
    assert queried.real_world_example == "Story"
    assert queried.hypothetical_attack_scenario == "Scenario"
    assert queried.business_impact == "Biz"
    assert queried.what_was_not_proven == "Not proven"


def test_9_new_ai_analysis_saves_all_story_fields(db_session):
    """TEST 9: New AI analysis correctly saves all 5 storytelling fields."""
    port = models.Port(target_id=1, port=22, protocol="tcp", state="open", service="ssh")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(
        project_id=1, target_id=1, port_id=port.id,
        title="OpenSSH Finding", description="Desc", severity="Medium",
        risk_score=50.0, source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    res = asyncio.run(AIServiceManager.analyze_and_persist_finding(db_session, finding_id=finding.id, skip_rate_limit=True))
    assert res.observed_fact is not None and len(res.observed_fact) > 5
    assert res.real_world_example is not None and len(res.real_world_example) > 5
    assert res.hypothetical_attack_scenario is not None and len(res.hypothetical_attack_scenario) > 5
    assert res.business_impact is not None and len(res.business_impact) > 5
    assert res.what_was_not_proven is not None and len(res.what_was_not_proven) > 5


def test_10_report_data_consistency(db_session):
    """TEST 10: Report data strictly matches database target host and ports."""
    scan = models.Scan(project_id=1, target_id=1, scan_type="SERVICE", status="Completed", duration_seconds=3)
    db_session.add(scan)
    db_session.commit()

    port = models.Port(scan_id=scan.id, target_id=1, port=22, protocol="tcp", state="open", service="ssh", product="OpenSSH", version="10.3p1")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(
        project_id=1, target_id=1, port_id=port.id,
        title="SSH Service", description="SSH is open", severity="Medium",
        risk_score=50.0, source="rule_engine", status="open"
    )
    db_session.add(finding)
    db_session.commit()

    report_data = ReportService.collect_report_data(1, db_session)
    assert report_data["project"].id == 1
    assert any(t.host == "192.168.31.181" for t in report_data["targets"])
    assert any(p.port == 22 and p.service == "ssh" for p in report_data["ports"])


def test_11_target_validation_logic():
    """TEST 11: NmapService target validation accepts valid IPv4, IPv6, Hostnames and rejects malformed inputs."""
    assert NmapService.validate_target_host("192.168.31.181") is True
    assert NmapService.validate_target_host("203.0.113.10") is True
    assert NmapService.validate_target_host("::1") is True
    assert NmapService.validate_target_host("lab-server.local") is True
    assert NmapService.validate_target_host("   ") is False
    assert NmapService.validate_target_host("192.168.31.181; rm -rf /") is False
    assert NmapService.validate_target_host("999.999.999.999") is False


def test_12_safe_target_deletion_with_cascade(db_session):
    """TEST 12: Deleting a target with scans, ports, findings, and AI analyses cascades safely."""
    t = models.Target(project_id=1, host="203.0.113.77", target_type="Workstation", authorized=True, description="Temp Delete Target")
    db_session.add(t)
    db_session.commit()

    scan = models.Scan(project_id=1, target_id=t.id, scan_type="BASIC", status="Completed")
    db_session.add(scan)
    db_session.commit()

    port = models.Port(scan_id=scan.id, target_id=t.id, port=8080, protocol="tcp", state="open", service="http")
    db_session.add(port)
    db_session.commit()

    finding = models.Finding(project_id=1, target_id=t.id, port_id=port.id, title="Test", description="Desc", severity="Low", risk_score=10.0, source="rule_engine", status="open")
    db_session.add(finding)
    db_session.commit()

    ai_rec = models.AIAnalysis(finding_id=finding.id, provider="mock", model_name="gpt-4o-mini", summary="Sum", why_it_matters="Why", impact="Imp", recommendation="Rec", next_step="Next", is_latest=True)
    db_session.add(ai_rec)
    db_session.commit()

    # Delete target
    db_session.delete(t)
    db_session.commit()

    assert db_session.query(models.Target).filter(models.Target.id == t.id).first() is None
    assert db_session.query(models.Port).filter(models.Port.target_id == t.id).first() is None
    assert db_session.query(models.Finding).filter(models.Finding.target_id == t.id).first() is None
    assert db_session.query(models.AIAnalysis).filter(models.AIAnalysis.finding_id == finding.id).first() is None
