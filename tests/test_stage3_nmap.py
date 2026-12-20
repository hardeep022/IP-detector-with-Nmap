import pytest
import xml.etree.ElementTree as ET
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base
from app.database import models
from app.services.nmap_service import NmapService

# In-memory SQLite DB for testing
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

def test_target_validation():
    assert NmapService.validate_target_host("192.168.56.10") is True
    assert NmapService.validate_target_host("win-lab-server.local") is True
    assert NmapService.validate_target_host("10.0.0.1") is True
    assert NmapService.validate_target_host("invalid host string with spaces") is False
    assert NmapService.validate_target_host("; rm -rf /") is False

def test_xml_parsing_standard():
    xml_data = """<?xml version="1.0"?>
    <nmaprun version="7.92">
      <host>
        <status state="up"/>
        <address addr="192.168.56.10" addrtype="ipv4"/>
        <hostnames><hostname name="lab-host"/></hostnames>
        <ports>
          <port protocol="tcp" portid="22">
            <state state="open"/>
            <service name="ssh" product="OpenSSH" version="8.2p1"/>
          </port>
        </ports>
      </host>
    </nmaprun>"""
    
    parsed = NmapService.parse_nmap_xml(xml_data)
    assert len(parsed) == 1
    assert parsed[0]["ip_address"] == "192.168.56.10"
    assert parsed[0]["hostname"] == "lab-host"
    assert len(parsed[0]["services"]) == 1
    assert parsed[0]["services"][0]["port"] == 22
    assert parsed[0]["services"][0]["service_name"] == "ssh"
    assert parsed[0]["services"][0]["product"] == "OpenSSH"
    assert parsed[0]["services"][0]["version"] == "8.2p1"

def test_xml_parsing_malformed():
    malformed_xml = "<nmaprun><host><address addr='192.168.1.1'>" # Unclosed XML tag
    with pytest.raises(ValueError, match="Malformed Nmap XML format"):
        NmapService.parse_nmap_xml(malformed_xml)

def test_xml_parsing_oversized():
    huge_xml = "<nmaprun>" + " " * (10 * 1024 * 1024 + 10) + "</nmaprun>"
    with pytest.raises(ValueError, match="exceeds maximum 10MB limit"):
        NmapService.parse_nmap_xml(huge_xml)

def test_unauthorized_scan_rejection(db):
    proj = models.Project(name="Test Proj", authorized_lab=True)
    db.add(proj)
    db.commit()

    target = models.Target(project_id=proj.id, host="192.168.56.10", authorized=False) # Unauthorized!
    db.add(target)
    db.commit()

    with pytest.raises(PermissionError, match="Scanning is disabled until this target is explicitly confirmed"):
        NmapService.execute_and_persist_scan(db, target.id, "BASIC")

@patch("shutil.which")
@patch("subprocess.run")
def test_subprocess_fixed_command_and_shell_false(mock_sub_run, mock_which):
    mock_which.return_value = "/usr/bin/nmap"
    mock_sub_run.return_value = MagicMock(stdout="<nmaprun></nmaprun>", stderr="", returncode=0)

    xml_out, duration = NmapService.run_nmap_subprocess("192.168.56.10", "SERVICE")
    
    mock_sub_run.assert_called_once()
    args, kwargs = mock_sub_run.call_args
    cmd_args = args[0]
    
    # Assert shell=False is enforced strictly
    assert kwargs.get("shell") is False
    # Assert argument array rather than string
    assert isinstance(cmd_args, list)
    assert cmd_args == ["/usr/bin/nmap", "-oX", "-", "-Pn", "-sT", "-sV", "-F", "-T4", "192.168.56.10"]

@patch("shutil.which")
@patch("subprocess.run")
def test_full_tcp_profile_command(mock_sub_run, mock_which):
    mock_which.return_value = "/usr/bin/nmap"
    mock_sub_run.return_value = MagicMock(stdout="<nmaprun></nmaprun>", stderr="", returncode=0)

    xml_out, duration = NmapService.run_nmap_subprocess("192.168.56.10", "FULL_TCP")
    
    mock_sub_run.assert_called_once()
    args, kwargs = mock_sub_run.call_args
    assert args[0] == ["/usr/bin/nmap", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", "192.168.56.10"]

@patch("shutil.which")
@patch("subprocess.run")
def test_full_tcp_service_two_stage_execution(mock_sub_run, mock_which):
    mock_which.return_value = "/usr/bin/nmap"
    stage1_xml = """<nmaprun version="7.92">
    <host><status state="up"/><address addr="192.168.56.10" addrtype="ipv4"/>
    <ports><port protocol="tcp" portid="22"><state state="open"/></port><port protocol="tcp" portid="80"><state state="open"/></port></ports>
    </host></nmaprun>"""
    stage2_xml = """<nmaprun version="7.92">
    <host><status state="up"/><address addr="192.168.56.10" addrtype="ipv4"/>
    <ports>
      <port protocol="tcp" portid="22"><state state="open"/><service name="ssh" product="OpenSSH" version="8.9p1"/></port>
      <port protocol="tcp" portid="80"><state state="open"/><service name="http" product="Apache" version="2.4.52"/></port>
    </ports>
    </host></nmaprun>"""

    mock_sub_run.side_effect = [
        MagicMock(stdout=stage1_xml, stderr="", returncode=0),
        MagicMock(stdout=stage2_xml, stderr="", returncode=0)
    ]

    xml_out, duration = NmapService.run_nmap_subprocess("192.168.56.10", "FULL_TCP_SERVICE")
    assert mock_sub_run.call_count == 2
    
    # Stage 1 call: full TCP port discovery (-p-)
    call1_args = mock_sub_run.call_args_list[0][0][0]
    assert call1_args == ["/usr/bin/nmap", "-oX", "-", "-Pn", "-sT", "-p-", "-T4", "192.168.56.10"]

    # Stage 2 call: service detection on discovered ports (22,80)
    call2_args = mock_sub_run.call_args_list[1][0][0]
    assert call2_args == ["/usr/bin/nmap", "-oX", "-", "-Pn", "-sT", "-sV", "-p", "22,80", "-T4", "192.168.56.10"]
    assert "OpenSSH" in xml_out
