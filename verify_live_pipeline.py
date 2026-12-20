import sys
import os
import urllib.request
import json
import asyncio

sys.path.insert(0, os.path.abspath("backend"))

from app.database.session import SessionLocal
from app.services.finding_engine import FindingEngine
from app.services.ai.service import AIServiceManager
from app.services.report_service import ReportService
from app.database import models

def main():
    print("==================================================")
    print("REDOPS AI - LIVE END-TO-END DATA INTEGRITY TEST")
    print("Target: 192.168.31.181 (Authorized Lab Target)")
    print("==================================================")

    # 1. Run Live Scan via API POST /api/scans/project/1
    print("\n[STEP 1] Executing Live Scan via API POST /api/scans/project/1...")
    url = "http://127.0.0.1:8000/api/scans/project/1"
    req_data = json.dumps({
        "target_id": 2,
        "scan_type": "SERVICE",
        "lab_environment_confirmed": True
    }).encode("utf-8")
    req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")

    with urllib.request.urlopen(req) as resp:
        scan_json = json.loads(resp.read().decode("utf-8"))
        print(f"  [OK] Scan ID: {scan_json['id']}")
        print(f"  [OK] Scan Status: {scan_json.get('status')}")
        print(f"  [OK] Target Host: {scan_json.get('target_host')}")
        print(f"  [OK] Discovered Ports: {scan_json.get('open_ports')}")
        print(f"  [OK] Duration: {scan_json.get('duration_seconds')}s")
        scan_id = scan_json['id']

    # 2. Database Entity Verification
    db = SessionLocal()
    try:
        print("\n[STEP 2] Verifying Database Target & Classification...")
        target = db.query(models.Target).filter(models.Target.id == 2).first()
        print(f"  [OK] Target Host: {target.host}")
        print(f"  [OK] Classification: {target.data_classification}")
        assert target.host == "192.168.31.181"
        assert target.data_classification == "LIVE_AUTHORIZED"

        print("\n[STEP 3] Verifying Discovered Port Records in Database...")
        ports = db.query(models.Port).filter(models.Port.scan_id == scan_id).all()
        print(f"  [OK] Ports discovered for Scan #{scan_id}: {len(ports)}")
        for p in ports:
            print(f"    -> Port {p.port}/{p.protocol} | Service: {p.service} | Product: {p.product} {p.version}")
        assert any(p.port == 22 and p.service == "ssh" for p in ports)

        print("\n[STEP 4] Evaluating Security Findings...")
        findings = FindingEngine.evaluate_findings_for_target(db, target.id)
        print(f"  [OK] Total findings for Target #{target.id}: {len(findings)}")
        for f in findings:
            p_str = f"{f.port.port}/{f.port.service}" if f.port else "Host-level"
            print(f"    -> Finding #{f.id}: [{f.severity}] {f.title} on {p_str} (Risk: {f.risk_score})")

        # 5. AI Security Analysis with Strict Factuality & Storytelling
        ssh_finding = next(f for f in findings if f.port and f.port.port == 22)
        print(f"\n[STEP 5] Generating AI Security Analysis for Finding #{ssh_finding.id} ({ssh_finding.title})...")
        ai_res = asyncio.run(AIServiceManager.analyze_and_persist_finding(
            db,
            finding_id=ssh_finding.id,
            is_regeneration=True,
            skip_rate_limit=True
        ))
        print(f"  [OK] AI Summary: {ai_res.summary}")
        print(f"  [OK] Section 1 (Observed Fact): {ai_res.observed_fact}")
        print(f"  [OK] Section 2 (Why It Matters): {ai_res.why_it_matters[:100]}...")
        print(f"  [OK] Section 3 (Real-World Story): {ai_res.real_world_example[:100]}...")
        print(f"  [OK] Section 4 (Hypothetical Scenario): {ai_res.hypothetical_attack_scenario[:100]}...")
        print(f"  [OK] Section 5 (Business Impact): {ai_res.business_impact[:100]}...")
        print(f"  [OK] Section 6 (What Was Not Proven): {ai_res.what_was_not_proven}")

        assert "22" in ai_res.observed_fact or "ssh" in ai_res.observed_fact.lower()
        assert "3389" not in ai_res.observed_fact
        assert "rdp" not in ai_res.observed_fact.lower()

        # 6. Report Consistency
        print("\n[STEP 6] Verifying Executive Report Assembly...")
        report_data = ReportService.collect_report_data(target.project_id, db)
        live_targets = [t.host for t in report_data["targets"] if t.id == target.id]
        live_ports = [f"{p.port}/{p.service}" for p in report_data["ports"] if p.target_id == target.id]
        print(f"  [OK] Report Target: {live_targets}")
        print(f"  [OK] Report Ports: {live_ports}")
        assert "192.168.31.181" in live_targets
        assert "22/ssh" in live_ports

        print("\n==================================================")
        print("ALL VERIFICATION CHECKS PASSED WITH 100% DATA INTEGRITY!")
        print("==================================================")

    finally:
        db.close()

if __name__ == "__main__":
    main()
