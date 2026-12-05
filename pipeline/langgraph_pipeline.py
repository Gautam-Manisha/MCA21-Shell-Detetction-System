import time
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from agents.rule_engine import evaluate_company
from agents.network_agent import get_company_network
from agents.anomaly_reasoning_agent import analyze_company_graph
from agents.compliance_rag_agent import get_legal_citations
from agents.ml_scorer import predict_ml_risk
from agents.verification_agent import verify_signals
from agents.explanation_agent import generate_explanation
from agents.document_extraction_agent import extract_from_pdf


class InvestigationState(TypedDict, total=False):
    cin: str
    pdf_path: str | None
    cached_explanation: str | None
    rule_result: dict[str, Any]
    doc_result: dict[str, Any] | None
    network: dict[str, Any]
    graph_analytics: dict[str, Any]
    legal_citations: list[dict[str, Any]]
    ml_result: dict[str, Any]
    verification: dict[str, Any]
    explanation: str
    explanation_source: str
    trace: list[dict[str, Any]]


def _add_trace(state: InvestigationState, agent: str, status: str, start: float, detail: str) -> list[dict]:
    ms = round((time.perf_counter() - start) * 1000, 1)
    entries = list(state.get("trace") or [])
    entries.append({
        "agent": agent,
        "status": status,
        "duration_ms": ms,
        "detail": detail,
    })
    return entries


def supervisor_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    cin = (state.get("cin") or "").strip().upper()
    rule_result = evaluate_company(cin)
    detail = f"Routed CIN {cin} -> {rule_result['status']}"
    return {
        "cin": cin,
        "rule_result": rule_result,
        "trace": _add_trace(state, "1. Supervisor Agent", "Done", t0, detail),
    }


def route_after_supervisor(state: InvestigationState) -> str:
    if state["rule_result"]["status"] == "NOT FOUND":
        return "not_found"
    if state.get("pdf_path"):
        return "document_extraction"
    return "skip_doc"


def document_extraction_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    pdf_path = state.get("pdf_path")
    doc_result = extract_from_pdf(pdf_path) if pdf_path else None
    detail = f"Extracted via {doc_result['extraction_method']}" if doc_result else "No PDF"
    return {
        "doc_result": doc_result,
        "trace": _add_trace(state, "2. Document Extraction Agent", "Done", t0, detail),
    }


def skip_document_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    return {
        "doc_result": None,
        "trace": _add_trace(state, "2. Document Extraction Agent", "Skipped", t0, "No PDF attached"),
    }


def entity_resolution_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    dir_count = len(state["rule_result"].get("directors", []))
    detail = f"Normalized CIN & {dir_count} director entities"
    return {"trace": _add_trace(state, "3. Entity Resolution Agent", "Done", t0, detail)}


def graph_construction_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    network = get_company_network(state["cin"])
    s = network.get("summary", {})
    detail = f"Built graph ({s.get('total_nodes', 0)} nodes, {s.get('total_edges', 0)} edges)"
    return {
        "network": network,
        "trace": _add_trace(state, "4. Graph Construction Agent", "Done", t0, detail),
    }


def anomaly_reasoning_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    analytics = analyze_company_graph(state["cin"])
    detail = (
        f"Cluster: {analytics['company_count_in_cluster']} cos, "
        f"Cycles: {len(analytics['circular_cycles'])}"
    )
    return {
        "graph_analytics": analytics,
        "trace": _add_trace(state, "5. Anomaly Reasoning Agent", "Done", t0, detail),
    }


def compliance_rag_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    reasons = state["rule_result"].get("reasons", [])
    has_cycle = state["graph_analytics"].get("has_circular_ownership", False)
    citations = get_legal_citations(reasons, has_cycle=has_cycle)
    detail = f"Retrieved {len(citations)} Companies Act clauses"
    return {
        "legal_citations": citations,
        "trace": _add_trace(state, "6. Compliance / RAG Agent", "Done", t0, detail),
    }


def verification_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    ml_result = predict_ml_risk(state["cin"])
    verification = verify_signals(state["rule_result"], ml_result, state["graph_analytics"])
    detail = (
        f"ML: {ml_result['ml_probability']}% · "
        f"Confidence: {verification['confidence_score']}%"
    )
    return {
        "ml_result": ml_result,
        "verification": verification,
        "trace": _add_trace(state, "7. Verification & ML Agent", "Done", t0, detail),
    }


def explanation_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    cached = state.get("cached_explanation")
    if cached:
        return {
            "explanation": cached,
            "explanation_source": "cached",
            "trace": _add_trace(state, "8. Explanation Agent (LLM)", "Done", t0, "Loaded cached summary"),
        }

    rr = state["rule_result"]
    comp_name = (rr.get("company") or {}).get("company_name") or state["cin"]
    exp = generate_explanation(
        company_name=comp_name,
        cin=state["cin"],
        status=rr["status"],
        risk_score=rr["risk_score"],
        reasons=rr["reasons"],
        evidence=rr["evidence"],
    )
    return {
        "explanation": exp["text"],
        "explanation_source": exp["source"],
        "trace": _add_trace(state, "8. Explanation Agent (LLM)", "Done", t0, f"Generated via {exp['source']}"),
    }


def human_approval_node(state: InvestigationState) -> dict:
    t0 = time.perf_counter()
    return {
        "trace": _add_trace(
            state,
            "9. Human Approval Agent",
            "Pending Human",
            t0,
            "Ready for investigator Approve / Dismiss",
        ),
    }


def _build_workflow():
    graph = StateGraph(InvestigationState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("document_extraction", document_extraction_node)
    graph.add_node("skip_doc", skip_document_node)
    graph.add_node("entity_resolution", entity_resolution_node)
    graph.add_node("graph_construction", graph_construction_node)
    graph.add_node("anomaly_reasoning", anomaly_reasoning_node)
    graph.add_node("compliance_rag", compliance_rag_node)
    graph.add_node("verification", verification_node)
    graph.add_node("explanation", explanation_node)
    graph.add_node("human_approval", human_approval_node)

    graph.set_entry_point("supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "not_found": END,
            "document_extraction": "document_extraction",
            "skip_doc": "skip_doc",
        },
    )
    graph.add_edge("document_extraction", "entity_resolution")
    graph.add_edge("skip_doc", "entity_resolution")
    graph.add_edge("entity_resolution", "graph_construction")
    graph.add_edge("graph_construction", "anomaly_reasoning")
    graph.add_edge("anomaly_reasoning", "compliance_rag")
    graph.add_edge("compliance_rag", "verification")
    graph.add_edge("verification", "explanation")
    graph.add_edge("explanation", "human_approval")
    graph.add_edge("human_approval", END)
    return graph.compile()


_WORKFLOW = None


def run_langgraph_pipeline(
    cin: str,
    pdf_path: str | None = None,
    cached_explanation: str | None = None,
) -> InvestigationState:
    """Execute the 9-agent LangGraph investigation pipeline for a CIN."""
    global _WORKFLOW
    if _WORKFLOW is None:
        _WORKFLOW = _build_workflow()

    return _WORKFLOW.invoke({
        "cin": cin,
        "pdf_path": pdf_path,
        "cached_explanation": cached_explanation,
        "trace": [],
    })
