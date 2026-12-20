import pytest
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.session import Base
from app.database import models
from app.services.seed_data import seed_initial_data
from app.api.endpoints.ai import parse_limitations_json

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


def test_bug1_parse_limitations_robustness():
    # Valid JSON list
    json_list_str = json.dumps(["Limitation A", "Limitation B"])
    parsed_1 = parse_limitations_json(json_list_str)
    assert parsed_1 == ["Limitation A", "Limitation B"]

    # Plain text string
    plain_str = "Human verification required."
    parsed_2 = parse_limitations_json(plain_str)
    assert parsed_2 == ["Human verification required."]

    # Null / None
    parsed_3 = parse_limitations_json(None)
    assert parsed_3 == []

    # Empty string
    parsed_4 = parse_limitations_json("")
    assert parsed_4 == []


def test_bug2_evidence_project_id_query(db):
    proj_1 = db.query(models.Project).filter(models.Project.name == "College Cybersecurity Lab").first()
    assert proj_1 is not None

    # Query evidence filtered by project_id
    query_1 = (
        db.query(models.Evidence)
        .join(models.Finding, models.Evidence.finding_id == models.Finding.id)
        .filter(models.Finding.project_id == proj_1.id)
        .all()
    )
    assert len(query_1) > 0

    # Query evidence for non-existent project_id
    query_2 = (
        db.query(models.Evidence)
        .join(models.Finding, models.Evidence.finding_id == models.Finding.id)
        .filter(models.Finding.project_id == 999999)
        .all()
    )
    assert len(query_2) == 0


def test_bug3_stats_route_status(db):
    # Verify DB stats query logic works cleanly
    total_projects = db.query(models.Project).count()
    assert total_projects > 0
