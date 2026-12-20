import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base
from app.database import models
from app.rules import RuleRegistry
from app.services.finding_engine import FindingEngine
from app.services.risk_engine import RiskEngine

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db_session = TestingSessionLocal()
    yield db_session
    db_session.close()
    Base.metadata.drop_all(bind=engine)

def test_rule_loader():
    rules = RuleRegistry.get_all_rules()
    rule_ids = [r.rule_id for r in rules]
    assert "REDOPS-WEB-001" in rule_ids
    assert "REDOPS-ADMIN-001" in rule_ids
    assert "REDOPS-INFO-001" in rule_ids
    assert "REDOPS-SURFACE-001" in rule_ids

def test_risk_engine_calculation():
    calc = RiskEngine.calculate_risk_score(
        severity="High",
        cvss_score=7.5,
        exposure_level="High",
        service_name="ssh",
        confidence_score="High"
    )
    assert calc["final_risk_score"] > 0
    assert calc["risk_level"] in ["Critical", "High", "Medium", "Low"]
    assert "Disclaiming" not in calc["formula_explanation"] # Formula explanation check

def test_finding_generation_and_duplicate_prevention(db):
    proj = models.Project(name="Rule Test Proj", authorized_lab=True)
    db.add(proj)
    db.commit()

    target = models.Target(project_id=proj.id, host="192.168.56.10", authorized=True)
    db.add(target)
    db.commit()

    scan = models.Scan(project_id=proj.id, target_id=target.id, scan_type="SERVICE", status="Completed")
    db.add(scan)
    db.commit()

    p1 = models.Port(scan_id=scan.id, target_id=target.id, port=80, protocol="tcp", state="open", service="http", product="Apache", version="2.4")
    p2 = models.Port(scan_id=scan.id, target_id=target.id, port=22, protocol="tcp", state="open", service="ssh", product="OpenSSH", version="8.2")
    p3 = models.Port(scan_id=scan.id, target_id=target.id, port=445, protocol="tcp", state="open", service="smb", product="Windows SMB", version="v1")
    db.add_all([p1, p2, p3])
    db.commit()

    # First Analysis Execution
    findings_1 = FindingEngine.evaluate_scan(db, scan.id)
    count_1 = db.query(models.Finding).filter(models.Finding.project_id == proj.id).count()
    assert count_1 > 0

    # Second Analysis Execution (Repeated scan analysis test)
    findings_2 = FindingEngine.evaluate_scan(db, scan.id)
    count_2 = db.query(models.Finding).filter(models.Finding.project_id == proj.id).count()
    
    # Assert Duplicate Prevention (Count must remain identical!)
    assert count_1 == count_2

def test_empty_scan_analysis(db):
    proj = models.Project(name="Empty Proj", authorized_lab=True)
    db.add(proj)
    db.commit()

    target = models.Target(project_id=proj.id, host="192.168.56.20", authorized=True)
    db.add(target)
    db.commit()

    scan = models.Scan(project_id=proj.id, target_id=target.id, scan_type="BASIC", status="Completed")
    db.add(scan)
    db.commit()

    findings = FindingEngine.evaluate_scan(db, scan.id)
    assert len(findings) == 0
