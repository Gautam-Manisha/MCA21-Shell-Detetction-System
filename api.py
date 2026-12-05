import json
import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from db.connection import get_connection
from agents.rule_engine import evaluate_company
from agents.network_agent import get_company_network
from agents.explanation_agent import generate_explanation
from agents.evaluation_agent import evaluate_dataset
from agents.document_extraction_agent import extract_from_pdf
from agents.entity_resolution_agent import run_entity_resolution
from agents.compliance_rag_agent import search_legal_corpus
from pipeline.langgraph_pipeline import run_langgraph_pipeline
from reports.report_generator import generate_case_pdf

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="MCA-21 Shell Company Detection API",
    description="MVP backend for corporate screening, network graph, and human review.",
    version="2.0.0",
)

cors_raw = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
allowed_origins = [o.strip() for o in cors_raw.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    cin: str = Field(min_length=1, max_length=21)


class DecisionRequest(BaseModel):
    decision: Literal["APPROVED", "DISMISSED", "PENDING"]
    note: str = ""


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/companies")
def list_companies(limit: int = 50):
    """Return sample companies along with any saved case status."""
    sql = """
    SELECT
        UPPER(TRIM(c.cin)) AS cin,
        c.company_name,
        c.company_status,
        c.state,
        cs.status AS screening_status,
        cs.risk_score,
        cs.reviewer_decision
    FROM public.companies c
    LEFT JOIN public.cases cs ON UPPER(TRIM(cs.cin)) = UPPER(TRIM(c.cin))
    ORDER BY
        CASE WHEN cs.risk_score IS NOT NULL THEN 0 ELSE 1 END,
        cs.risk_score DESC NULLS LAST,
        c.company_name
    LIMIT %s;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (limit,))
            rows = cur.fetchall()
            cols = [d.name for d in cur.description]

    items = []
    for row in rows:
        item = dict(zip(cols, row))
        if item.get("risk_score") is not None:
            item["risk_score"] = float(item["risk_score"])
        items.append(item)
    return {"companies": items}


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest):
    """Run the 9-agent LangGraph pipeline for a CIN and save result to cases."""
    cin = req.cin.strip().upper()

    # Check if an explanation and reviewer decision already exist in cases
    reviewer_decision = "PENDING"
    reviewer_note = ""
    cached_explanation = None

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT explanation, reviewer_decision, reviewer_note "
                "FROM public.cases WHERE cin = %s;",
                (cin,),
            )
            existing = cur.fetchone()
            if existing:
                cached_explanation, reviewer_decision, reviewer_note = existing

    state = run_langgraph_pipeline(cin, cached_explanation=cached_explanation)
    result = state["rule_result"]

    if result["status"] == "NOT FOUND":
        raise HTTPException(status_code=404, detail="Company CIN not found in database.")

    company_name = (result["company"] or {}).get("company_name") or cin
    explanation_text = state.get("explanation", "")
    explanation_source = state.get("explanation_source", "fallback_template")

    # Save or update the case in PostgreSQL
    upsert_sql = """
    INSERT INTO public.cases (
        cin, company_name, status, risk_score, reasons, evidence, explanation
    )
    VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s)
    ON CONFLICT (cin) DO UPDATE SET
        company_name = EXCLUDED.company_name,
        status = EXCLUDED.status,
        risk_score = EXCLUDED.risk_score,
        reasons = EXCLUDED.reasons,
        evidence = EXCLUDED.evidence,
        explanation = COALESCE(public.cases.explanation, EXCLUDED.explanation),
        updated_at = NOW();
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                upsert_sql,
                (
                    cin,
                    company_name,
                    result["status"],
                    result["risk_score"],
                    json.dumps(result["reasons"]),
                    json.dumps(result["evidence"]),
                    explanation_text,
                ),
            )
            conn.commit()

    return {
        **result,
        "explanation": explanation_text,
        "explanation_source": explanation_source,
        "reviewer_decision": reviewer_decision,
        "reviewer_note": reviewer_note or "",
        "graph_analytics": state.get("graph_analytics", {}),
        "legal_citations": state.get("legal_citations", []),
        "ml_result": state.get("ml_result", {}),
        "verification": state.get("verification", {}),
        "agent_trace": state.get("trace", []),
    }


@app.get("/api/companies/{cin}/network")
def company_network(cin: str):
    """Return 1-hop relationship graph nodes and edges for a CIN."""
    data = get_company_network(cin)
    if data.get("error"):
        raise HTTPException(status_code=404, detail=data["error"])
    return data


@app.post("/api/cases/{cin}/decision")
def save_decision(cin: str, req: DecisionRequest):
    """Save the human investigator's APPROVE / DISMISS decision."""
    clean_cin = cin.strip().upper()
    sql = """
    UPDATE public.cases
    SET reviewer_decision = %s,
        reviewer_note = %s,
        updated_at = NOW()
    WHERE cin = %s
    RETURNING cin;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (req.decision, req.note.strip(), clean_cin))
            row = cur.fetchone()
            conn.commit()

    if row is None:
        raise HTTPException(status_code=404, detail="Analyze the company first before saving a decision.")

    return {"cin": clean_cin, "reviewer_decision": req.decision, "note": req.note.strip()}


@app.get("/api/evaluation")
def evaluation():
    """Return Precision, Recall, and F1 against Strike-Off companies."""
    return evaluate_dataset()


@app.post("/api/documents/upload")
async def upload_filing_pdf(file: UploadFile = File(...)):
    """Extract text and MCA-21 fields from an uploaded filing PDF."""
    filename = os.path.basename(file.filename or "filing.pdf")
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    save_path = UPLOAD_DIR / filename
    content = await file.read()
    save_path.write_bytes(content)

    result = extract_from_pdf(str(save_path))
    return {"filename": filename, **result}


@app.get("/api/entity-resolution")
def entity_resolution(threshold: int = 82):
    """Scan PostgreSQL directors and addresses for fuzzy-matched variants."""
    if threshold < 50 or threshold > 100:
        raise HTTPException(status_code=400, detail="Threshold must be between 50 and 100.")
    return run_entity_resolution(threshold=threshold)


@app.get("/api/legal-search")
def legal_search(q: str):
    """Retrieve matching Companies Act, 2013 clauses via RAG."""
    if not q or not q.strip():
        raise HTTPException(status_code=400, detail="Query string 'q' is required.")
    return {"query": q.strip(), "clauses": search_legal_corpus(q.strip())}


@app.get("/api/cases/{cin}/report")
def download_case_report(cin: str):
    """Generate and download a PDF Compliance Investigation Report."""
    clean_cin = cin.strip().upper()
    pdf_bytes = generate_case_pdf(clean_cin)
    if pdf_bytes is None:
        raise HTTPException(status_code=404, detail="Company CIN not found.")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="investigation_{clean_cin}.pdf"'
        },
    )
