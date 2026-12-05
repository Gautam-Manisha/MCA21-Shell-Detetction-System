from fastapi.testclient import TestClient

from agents.compliance_rag_agent import get_legal_citations, search_legal_corpus
from agents.anomaly_reasoning_agent import analyze_company_graph
from api import app

client = TestClient(app)


def test_legal_rag_retrieves_relevant_sections():
    clauses = get_legal_citations(["SHARED_DIRECTOR", "SHARED_ADDRESS"])
    assert len(clauses) > 0
    sections = " ".join(c["section"] for c in clauses)
    assert "165" in sections or "12" in sections

    sbo_results = search_legal_corpus("Significant Beneficial Owner 10% threshold Section 90")
    assert len(sbo_results) > 0
    assert any("90" in c["section"] for c in sbo_results)


def test_graph_analytics_runs_on_company():
    res = analyze_company_graph("AAA-0103")
    assert res["cluster_size"] > 0
    assert res["company_count_in_cluster"] >= 1
    assert isinstance(res["top_hubs"], list)


def test_phase2_api_integration():
    analyze_res = client.post("/api/analyze", json={"cin": "AAA-0103"})
    assert analyze_res.status_code == 200
    body = analyze_res.json()
    assert "legal_citations" in body and len(body["legal_citations"]) > 0
    assert "graph_analytics" in body and body["graph_analytics"]["cluster_size"] > 0

    legal_res = client.get("/api/legal-search?q=Section%2090%20SBO")
    assert legal_res.status_code == 200
    assert len(legal_res.json()["clauses"]) > 0
