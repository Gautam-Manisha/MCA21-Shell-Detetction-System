from fastapi.testclient import TestClient

from agents.rule_engine import _check_capital_mismatch, _check_shared_address, evaluate_company
from agents.explanation_agent import build_fallback_explanation
from api import app

client = TestClient(app)


def test_capital_mismatch_rule():
    company = {"authorized_capital": 1000000, "paid_up_capital": 10000, "capital_ratio": 100.0}
    result = _check_capital_mismatch(company)
    assert result is not None
    assert result["capital_ratio"] == 100.0


def test_shared_address_rule():
    company = {"address_company_count": 15, "building_company_count": 15, "address_key": "addr-1"}
    result = _check_shared_address(company)
    assert result is not None
    assert result["address_company_count"] == 15


def test_fallback_explanation_clean_company():
    text = build_fallback_explanation("ABC Ltd", "CIN123", "NOT FLAGGED", 0.0, [], {})
    assert "did not trigger any shell-company screening rules" in text


def test_health_and_companies_api():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

    comp_res = client.get("/api/companies?limit=5")
    assert comp_res.status_code == 200
    companies = comp_res.json()["companies"]
    assert len(companies) > 0

    first_cin = companies[0]["cin"]
    analyze_res = client.post("/api/analyze", json={"cin": first_cin})
    assert analyze_res.status_code == 200
    body = analyze_res.json()
    assert body["cin"] == first_cin
    assert body["status"] in ("FLAGGED", "NOT FLAGGED", "INSUFFICIENT DATA")
    assert "explanation" in body


def test_missing_company_returns_404():
    res = client.post("/api/analyze", json={"cin": "NONEXISTENT_CIN_999"})
    assert res.status_code == 404
