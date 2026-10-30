import json
import urllib.request
import pytest
from pipeline import analyze_company
from agents.network_intelligence import get_company_network
from agents.company_intelligence import get_company
from agents.address_entity import get_address_exposure
from agents.director_intelligence import get_company_directors, get_director_exposure
from agents.ownership_intelligence import get_ownership_exposure


def test_scenario_a_not_flagged():
    """Scenario A: Complete data, balanced capital, isolated entity -> NOT FLAGGED"""
    cin = "SYN-DEMO-001"
    report = analyze_company(cin)

    assert report["status"] == "NOT FLAGGED"
    assert report["review_required"] is False
    assert report["indicators"] == []
    assert report["missing_data"] == []
    assert report["company"]["company_name"] == "SYNTHETIC DEMO VERIFIED COMMERCIAL ENTERPRISES LIMITED"
    assert report["company"]["company_status"] == "Active"
    assert float(report["company"]["authorized_capital"]) == 10000000.0
    assert float(report["company"]["paid_up_capital"]) == 10000000.0
    assert report["address_analysis"]["shared_count"] == 1
    assert len(report["director_information"]) == 2

    # Verify direct network intelligence
    net = get_company_network(cin)
    assert net["summary"]["companies"] == 1
    assert net["summary"]["directors"] == 2
    assert net["summary"]["addresses"] == 1
    assert net["summary"]["ownership_links"] == 0


def test_scenario_b_insufficient_data():
    """Scenario B: Deliberately incomplete source parameters -> INSUFFICIENT DATA"""
    cin = "SYN-DEMO-002"
    report = analyze_company(cin)

    assert report["status"] == "INSUFFICIENT DATA"
    assert report["review_required"] is False
    assert report["indicators"] == []
    assert "capital_ratio" in report["missing_data"]
    assert "address_count" in report["missing_data"]
    assert report["company"]["company_name"] == "SYNTHETIC DEMO PENDING REGISTRATION VENTURES LLP"
    assert report["company"]["authorized_capital"] is None
    assert report["company"]["paid_up_capital"] is None

    # Company record exists in database, so network call succeeds
    net = get_company_network(cin)
    assert len(net["nodes"]) >= 1
    assert net["summary"]["companies"] == 1


def test_scenario_c_flagged():
    """Scenario C: Capital anomaly, shared address cluster, shared directors, ownership -> FLAGGED"""
    cin = "SYN-DEMO-003"
    report = analyze_company(cin)

    assert report["status"] == "FLAGGED"
    assert report["review_required"] is True
    assert "CAPITAL_ANOMALY" in report["indicators"]
    assert "SHARED_REGISTERED_ADDRESS" in report["indicators"]
    assert report["evidence"]["CAPITAL_ANOMALY"]["value"] == 50.0
    assert report["evidence"]["CAPITAL_ANOMALY"]["threshold"] == 10
    assert report["evidence"]["SHARED_REGISTERED_ADDRESS"]["value"] == 13
    assert report["evidence"]["SHARED_REGISTERED_ADDRESS"]["threshold"] == 10
    assert report["missing_data"] == []
    assert len(report["ownership_analysis"]["subsidiary_companies"]) == 1
    assert report["ownership_analysis"]["subsidiary_companies"][0]["child_cin"] == "AAA-0103"

    # Verify corporate network intelligence
    net = get_company_network(cin)
    assert net["summary"]["companies"] >= 12
    assert net["summary"]["ownership_links"] >= 1
    assert any(e["relationship_type"] == "OWNS" for e in net["edges"])
    assert any(e["relationship_type"] == "REGISTERED_AT" for e in net["edges"])
    assert any(e["relationship_type"] == "HAS_DIRECTOR" for e in net["edges"])


def test_fastapi_endpoints():
    """Verify classification through live FastAPI /analyze and /network endpoints"""
    base_url = "http://127.0.0.1:8000"

    expected = {
        "SYN-DEMO-001": {"status": "NOT FLAGGED", "review": False, "indicators": 0},
        "SYN-DEMO-002": {"status": "INSUFFICIENT DATA", "review": False, "indicators": 0},
        "SYN-DEMO-003": {"status": "FLAGGED", "review": True, "indicators": 2},
    }

    for cin, exp in expected.items():
        # POST /analyze
        req = urllib.request.Request(
            f"{base_url}/analyze",
            data=json.dumps({"cin": cin}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["status"] == exp["status"]
            assert data["review_required"] == exp["review"]
            assert len(data["indicators"]) == exp["indicators"]

        # GET /api/companies/{cin}/network
        req_net = urllib.request.Request(f"{base_url}/api/companies/{cin}/network")
        with urllib.request.urlopen(req_net) as resp_net:
            assert resp_net.status == 200
            net_data = json.loads(resp_net.read().decode("utf-8"))
            assert len(net_data["nodes"]) > 0


if __name__ == "__main__":
    print("Testing Scenario A...")
    test_scenario_a_not_flagged()
    print("PASS: Scenario A (NOT FLAGGED)")

    print("Testing Scenario B...")
    test_scenario_b_insufficient_data()
    print("PASS: Scenario B (INSUFFICIENT DATA)")

    print("Testing Scenario C...")
    test_scenario_c_flagged()
    print("PASS: Scenario C (FLAGGED)")

    print("Testing FastAPI live endpoints...")
    test_fastapi_endpoints()
    print("PASS: FastAPI endpoints verified for all 3 scenarios")

    print("\nALL AUTOMATED TESTS PASSED SUCCESSFULLY!")
