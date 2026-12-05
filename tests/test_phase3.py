from fastapi.testclient import TestClient

from agents.ml_scorer import predict_ml_risk
from agents.evaluation_agent import evaluate_dataset
from pipeline.langgraph_pipeline import run_langgraph_pipeline
from api import app

client = TestClient(app)


def test_ml_scorer_returns_probability():
    res = predict_ml_risk("AAA-0103")
    assert 0.0 <= res["ml_probability"] <= 100.0
    assert res["model_name"] == "RandomForestClassifier"
    assert "max_director_companies" in res["features"]


def test_langgraph_pipeline_executes_9_agents():
    state = run_langgraph_pipeline("AAA-0103")
    trace = state["trace"]
    assert len(trace) == 9
    assert trace[0]["agent"] == "1. Supervisor Agent"
    assert trace[-1]["agent"] == "9. Human Approval Agent"
    assert state["verification"]["confidence_score"] > 0


def test_ablation_study_and_analyze_api():
    eval_res = evaluate_dataset()
    assert len(eval_res["ablation_study"]) == 3

    api_res = client.post("/api/analyze", json={"cin": "AAA-0103"})
    assert api_res.status_code == 200
    body = api_res.json()
    assert "ml_result" in body
    assert "verification" in body
    assert len(body["agent_trace"]) == 9
