import pytest
from app.services.risk_engine import RiskEngine
from app.services.nmap_service import NmapService

def test_risk_engine_calculation():
    res = RiskEngine.calculate_risk_score(
        severity="Critical",
        cvss_score=9.8,
        exposure_level="High",
        service_name="ftp",
        confidence_score=95.0
    )
    assert res["final_risk_score"] > 85.0
    assert "severity_weight" in res

def test_nmap_xml_parser():
    xml_sample = """<?xml version="1.0" encoding="UTF-8"?>
    <nmaprun version="7.92">
        <host>
            <status state="up"/>
            <address addr="10.0.40.10" addrtype="ipv4"/>
            <ports>
                <port protocol="tcp" portid="21">
                    <state state="open"/>
                    <service name="ftp" product="vsftpd" version="2.3.4"/>
                </port>
            </ports>
        </host>
    </nmaprun>
    """
    hosts = NmapService.parse_nmap_xml(xml_sample)
    assert len(hosts) == 1
    assert hosts[0]["ip_address"] == "10.0.40.10"
    assert len(hosts[0]["services"]) == 1
    assert hosts[0]["services"][0]["port"] == 21
    assert len(hosts[0]["findings"]) == 1
    assert "vsftpd 2.3.4 Backdoor" in hosts[0]["findings"][0]["title"]
