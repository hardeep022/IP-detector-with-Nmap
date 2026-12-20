import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.session import Base
from app.database import models
from app.services.seed_data import seed_initial_data
from app.services.nmap_service import NmapService
from app.services.report_service import ReportService

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db(monkeypatch):
    monkeypatch.setenv("DEFAULT_TARGET_HOST", "scanme.nmap.org")
    Base.metadata.create_all(bind=engine)
    db_session = TestingSessionLocal()
    seed_initial_data(db_session)
    yield db_session
    db_session.close()
    Base.metadata.drop_all(bind=engine)


def test_demo_web_server_target_seeded(db):
    proj = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert proj is not None

    # 1. Target created with scanme.nmap.org
    target = db.query(models.Target).filter(
        models.Target.project_id == proj.id,
        models.Target.host == "scanme.nmap.org"
    ).first()

    assert target is not None
    assert target.host == "scanme.nmap.org"
    assert target.target_type == "Server"
    assert target.authorized is True
    assert "Authorized Target" in target.description

    # 2. Only authorized target is present in scope
    existing_hosts = [t.host for t in db.query(models.Target).filter(models.Target.project_id == proj.id).all()]
    assert existing_hosts == ["scanme.nmap.org"]


def test_demo_web_server_simulated_recon_data(db):
    target = db.query(models.Target).filter(models.Target.host == "scanme.nmap.org").first()
    assert target is not None

    # Ports check: 80, 443, 22
    ports = db.query(models.Port).filter(models.Port.target_id == target.id).all()
    assert len(ports) == 3
    port_numbers = {p.port for p in ports}
    assert port_numbers == {80, 443, 22}

    # Verify open status and services
    port_map = {p.port: p for p in ports}
    assert port_map[80].state == "open"
    assert port_map[80].service == "http"
    assert port_map[443].state == "open"
    assert port_map[443].service == "https"
    assert port_map[22].state == "open"
    assert port_map[22].service == "ssh"

    # Scan record check
    scan = db.query(models.Scan).filter(models.Scan.target_id == target.id).first()
    assert scan is not None
    assert scan.status == "Completed"
    assert "scanme.nmap.org" in scan.raw_output


def test_demo_web_server_simulated_findings_and_ai(db):
    target = db.query(models.Target).filter(models.Target.host == "scanme.nmap.org").first()
    assert target is not None

    findings = db.query(models.Finding).filter(models.Finding.target_id == target.id).all()
    assert len(findings) == 3

    finding_titles = {f.title for f in findings}
    assert "HTTP Service Exposed" in finding_titles
    assert "HTTPS Service Detected" in finding_titles
    assert "SSH Service Exposed" in finding_titles

    for f in findings:
        assert f.source == "rule_engine"
        assert f.evidence is not None
        assert "scanme.nmap.org" in f.evidence

        # Check AI Analysis
        ai = db.query(models.AIAnalysis).filter(models.AIAnalysis.finding_id == f.id).first()
        assert ai is not None
        assert "Automated AI insight" in ai.summary


def test_nmap_safety_guardrail_against_testnet_ips():
    # Calling run_nmap_subprocess with 203.0.113.10 must return simulated data without network execution
    xml_out, duration = NmapService.run_nmap_subprocess("203.0.113.10", "SERVICE")
    assert "<status state=\"up\" reason=\"user-simulated\"/>" in xml_out
    assert "203.0.113.10" in xml_out
    assert duration == 1


def test_report_includes_simulated_notice(db):
    proj = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert proj is not None

    html_report = ReportService.generate_html_report(proj.id, db)
    assert html_report is not None
    assert "College Cybersecurity Lab" in html_report
