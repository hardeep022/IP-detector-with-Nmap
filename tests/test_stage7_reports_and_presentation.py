import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.session import Base
from app.database import models
from app.services.seed_data import seed_initial_data, reset_demo_data
from app.services.report_service import ReportService, mask_secrets

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db_session = TestingSessionLocal()
    seed_initial_data(db_session)
    yield db_session
    db_session.close()
    Base.metadata.drop_all(bind=engine)


def test_secret_filtering():
    raw_text = "Nmap scan output password=supersecret123 and bearer_token: eyJhbGciOi... plus AKIA1234567890ABCDEF key"
    masked = mask_secrets(raw_text)

    assert "supersecret123" not in masked
    assert "AKIA1234567890ABCDEF" not in masked
    assert "[REDACTED SECRET]" in masked or "[REDACTED AWS KEY]" in masked


def test_html_report_generation(db):
    proj = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert proj is not None

    html_content = ReportService.generate_html_report(proj.id, db)

    # 1. Check title & headers
    assert "REDOPS AI" in html_content
    assert "AI-Assisted Penetration Testing Report" in html_content
    assert "Hardeep Singh" in html_content
    assert "2026" in html_content
    assert "Executive Summary" in html_content
    assert "Assessment Scope" in html_content
    assert "Methodology" in html_content

    # 2. Check mandatory disclaimers & text
    assert "Testing was performed only against targets explicitly designated as authorized security-lab targets." in html_content
    assert "The platform does not automatically exploit targets." in html_content
    assert "This is an internal RedOps AI prioritization score and is not an official CVSS score." in html_content
    assert "Relevant ATT&CK Technique" in html_content
    assert "AI-generated content requires human verification." in html_content


def test_pdf_report_generation(db):
    proj = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert proj is not None

    pdf_bytes = ReportService.generate_pdf_report(proj.id, db)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 500
    assert pdf_bytes.startswith(b"%PDF-")


def test_missing_data_handling(db):
    # Create empty project
    empty_proj = models.Project(
        name="Empty Lab Project",
        description="Project with no targets or findings",
        authorized_lab=True
    )
    db.add(empty_proj)
    db.commit()
    db.refresh(empty_proj)

    html_content = ReportService.generate_html_report(empty_proj.id, db)

    assert "Not available." in html_content
    assert "Empty Lab Project" in html_content


def test_demo_reset(db):
    # Add a user-created non-demo project
    user_proj = models.Project(
        name="User Custom Production Lab",
        description="User created project",
        authorized_lab=True
    )
    db.add(user_proj)
    db.commit()

    # Trigger demo reset
    res = reset_demo_data(db)

    assert res["status"] == "success"

    # User project must still exist
    user_exists = db.query(models.Project).filter(models.Project.name == "User Custom Production Lab").first()
    assert user_exists is not None

    # Demo project must be re-seeded
    demo_exists = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert demo_exists is not None
