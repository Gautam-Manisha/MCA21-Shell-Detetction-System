from db.connection import get_connection
from agents.rule_engine import evaluate_company


def evaluate_dataset() -> dict:
    """
    Run the rule engine across all companies in PostgreSQL and compare
    FLAGGED predictions against actual Strike-Off companies (ground truth).
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT UPPER(TRIM(cin)), company_status
                FROM public.companies
                ORDER BY cin;
                """
            )
            rows = cur.fetchall()

    tp = fp = fn = tn = 0

    for cin, company_status in rows:
        is_struck_off = "strike" in (company_status or "").lower()
        # Exclude the status rule itself so we test structural rules fairly
        result = evaluate_company(cin, include_strike_off=False)
        predicted_flagged = result["status"] == "FLAGGED"

        if predicted_flagged and is_struck_off:
            tp += 1
        elif predicted_flagged and not is_struck_off:
            fp += 1
        elif not predicted_flagged and is_struck_off:
            fn += 1
        else:
            tn += 1

    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
    f1 = (
        round(2 * precision * recall / (precision + recall), 4)
        if (precision + recall) > 0
        else 0.0
    )

    return {
        "total_companies": len(rows),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "note": "Evaluated using structural rules (shared director, shared address, capital mismatch) against Strike-Off status in sample.",
    }
