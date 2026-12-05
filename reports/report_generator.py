from datetime import datetime, timezone
from fpdf import FPDF

from db.connection import get_connection
from pipeline.langgraph_pipeline import run_langgraph_pipeline


def _safe_text(value) -> str:
    """Ensure text is Latin-1 compatible for standard PDF Helvetica font."""
    text = str(value if value is not None else "-")
    return (
        text.replace("₹", "Rs. ")
        .replace("—", "-")
        .replace("–", "-")
        .replace("→", "->")
        .encode("latin-1", errors="replace")
        .decode("latin-1")
    )


def generate_case_pdf(cin: str) -> bytes | None:
    """
    Build a downloadable Compliance Investigation PDF report for a CIN.
    Returns PDF bytes, or None if the company does not exist.
    """
    clean_cin = (cin or "").strip().upper()
    if not clean_cin:
        return None

    reviewer_decision = "PENDING"
    reviewer_note = ""
    cached_explanation = None

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT explanation, reviewer_decision, reviewer_note "
                "FROM public.cases WHERE cin = %s;",
                (clean_cin,),
            )
            row = cur.fetchone()
            if row:
                cached_explanation, reviewer_decision, reviewer_note = row

    state = run_langgraph_pipeline(clean_cin, cached_explanation=cached_explanation)
    rr = state["rule_result"]
    if rr["status"] == "NOT FOUND":
        return None

    comp = rr.get("company") or {}
    ml = state.get("ml_result") or {}
    ver = state.get("verification") or {}
    ga = state.get("graph_analytics") or {}
    citations = state.get("legal_citations") or []

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, text="MCA-21 COMPLIANCE INVESTIGATION REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=9)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pdf.cell(0, 5, text=_safe_text(f"Generated: {ts} | Preliminary Screening Summary"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 1. Company Profile
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, text="1. Company Profile", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    profile_lines = [
        f"Company Name: {comp.get('company_name') or clean_cin}",
        f"CIN: {clean_cin} | Registry Status: {comp.get('company_status') or '-'}",
        f"ROC / State: {comp.get('roc') or '-'} / {comp.get('state') or '-'}",
        f"Incorporation Date: {comp.get('registration_date') or '-'}",
        f"Authorized Capital: Rs. {comp.get('authorized_capital') or '-'} | Paid-Up Capital: Rs. {comp.get('paid_up_capital') or '-'}",
        f"Registered Office: {comp.get('registered_office_address') or '-'}",
    ]
    for line in profile_lines:
        pdf.multi_cell(0, 6, text=_safe_text(line), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # 2. Risk & ML Summary
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, text="2. Screening & ML Verification Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    reasons_str = ", ".join(rr.get("reasons", [])) or "None"
    summary_lines = [
        f"Screening Status: {rr['status']} | Composite Risk Score: {rr['risk_score']} / 6.0",
        f"ML Risk Probability (RandomForest): {ml.get('ml_probability', 0)}% | Verification Confidence: {ver.get('confidence_score', 0)}% ({ver.get('signal_agreement', '-')})",
        f"Triggered Rules: {reasons_str}",
        f"Graph Cluster: {ga.get('company_count_in_cluster', 0)} connected companies | Circular Ownership Cycles: {len(ga.get('circular_cycles', []))}",
    ]
    for line in summary_lines:
        pdf.multi_cell(0, 6, text=_safe_text(line), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # 3. AI Summary
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, text="3. Plain-Language Case Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.multi_cell(0, 6, text=_safe_text(state.get("explanation", "")), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # 4. Directors
    directors = rr.get("directors") or []
    if directors:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, text=f"4. Linked Directors ({len(directors)})", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=10)
        for d in directors:
            pdf.cell(
                0,
                6,
                text=_safe_text(f"- {d.get('name') or '-'} (DIN: {d.get('din')}) -> {d.get('company_count')} companies"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
        pdf.ln(2)

    # 5. Legal Citations
    if citations:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, text="5. Cited Legal Clauses (Companies Act, 2013 RAG)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=10)
        for c in citations:
            pdf.multi_cell(
                0,
                6,
                text=_safe_text(f"- {c['section']} ({c['title']}): {c['summary']}"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
        pdf.ln(2)

    # 6. Human Decision
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, text="6. Human-in-the-Loop Investigator Decision", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, text=_safe_text(f"Reviewer Decision: {reviewer_decision}"), new_x="LMARGIN", new_y="NEXT")
    if reviewer_note:
        pdf.multi_cell(0, 6, text=_safe_text(f"Investigator Note: {reviewer_note}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(
        0,
        5,
        text="Disclaimer: This report is an automated preliminary screening aid generated from MCA-21 style registry data and does not constitute a legal determination of fraud.",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    return bytes(pdf.output())
