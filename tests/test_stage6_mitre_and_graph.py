import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base
from app.database import models
from app.services.seed_data import seed_initial_data
from app.services.finding_engine import FindingEngine
from app.api.endpoints.attack_surface import get_attack_surface_graph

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

def test_curated_mitre_dataset(db):
    techs = db.query(models.MITRETechnique).all()
    tech_ids = [t.technique_id for t in techs]
    assert "T1046" in tech_ids
    assert "T1021.002" in tech_ids
    assert "T1021.001" in tech_ids
    assert "T1082" in tech_ids

def test_finding_to_technique_mapping(db):
    proj = db.query(models.Project).first()
    findings = db.query(models.Finding).filter(models.Finding.project_id == proj.id).all()
    assert len(findings) > 0

    maps = db.query(models.FindingTechnique).all()
    assert len(maps) > 0
    assert maps[0].confidence in ["High", "Medium", "Low"]
    assert "Relevant ATT&CK Technique" in maps[0].rationale

def test_attack_surface_graph_generation(db):
    proj = db.query(models.Project).first()
    graph = get_attack_surface_graph(proj.id, db)

    assert "nodes" in graph
    assert "edges" in graph
    assert "metadata" in graph
    
    node_types = set(n["type"] for n in graph["nodes"])
    assert "PROJECT" in node_types
    assert "TARGET" in node_types
    assert "PORT" in node_types
    assert "SERVICE" in node_types
    assert "FINDING" in node_types

def test_duplicate_mitre_mapping_prevention(db):
    finding = db.query(models.Finding).first()
    tech = db.query(models.MITRETechnique).first()

    # Create mapping
    m1 = models.FindingTechnique(finding_id=finding.id, technique_id=tech.id, rationale="Test 1")
    db.add(m1)
    db.commit()

    count_before = db.query(models.FindingTechnique).filter(
        models.FindingTechnique.finding_id == finding.id,
        models.FindingTechnique.technique_id == tech.id
    ).count()

    # Re-run rule mapping helper
    FindingEngine.create_finding_mitre_mappings(db, finding, "REDOPS-ADMIN-001")

    count_after = db.query(models.FindingTechnique).filter(
        models.FindingTechnique.finding_id == finding.id,
        models.FindingTechnique.technique_id == tech.id
    ).count()

    # Assert count does not duplicate
    assert count_before == count_after
