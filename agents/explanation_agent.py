import json
import os
import urllib.error
import urllib.request
from dotenv import load_dotenv

load_dotenv()


def build_fallback_explanation(
    company_name: str,
    cin: str,
    status: str,
    risk_score: float,
    reasons: list[str],
    evidence: dict,
) -> str:
    """Build a plain-English summary strictly from rule engine evidence."""
    name = company_name or cin

    if status == "NOT FLAGGED":
        return (
            f"{name} ({cin}) did not trigger any shell-company screening rules "
            f"(Risk Score: {risk_score}). No shared-director, shared-address, or "
            f"capital-mismatch anomalies were found in the available records."
        )

    if status == "INSUFFICIENT DATA":
        return (
            f"{name} ({cin}) could not be fully screened because required "
            f"address or capital fields are missing in the database. "
            f"Manual verification of registry records is recommended."
        )

    parts = []
    if "SHARED_DIRECTOR" in reasons:
        dirs = evidence.get("SHARED_DIRECTOR", [])
        top = dirs[0] if dirs else {}
        parts.append(
            f"director {top.get('name', 'Unknown')} (DIN {top.get('din', '-')}) "
            f"is linked to {top.get('company_count', '?')} companies"
        )
    if "SHARED_ADDRESS" in reasons:
        addr = evidence.get("SHARED_ADDRESS", {})
        cnt = addr.get("address_company_count") or addr.get("building_company_count")
        parts.append(f"its registered address/building is shared by {cnt} entities")
    if "CAPITAL_MISMATCH" in reasons:
        cap = evidence.get("CAPITAL_MISMATCH", {})
        parts.append(
            f"its authorized capital is {cap.get('capital_ratio')}x its paid-up capital"
        )
    if "STRUCK_OFF_STATUS" in reasons:
        st = evidence.get("STRUCK_OFF_STATUS", {}).get("company_status", "Strike Off")
        parts.append(f"its registry status is '{st}'")

    joined = "; ".join(parts) if parts else "multiple structural indicators"
    return (
        f"{name} ({cin}) is flagged for preliminary review with a risk score of "
        f"{risk_score} because {joined}. This is an automated screening signal, "
        f"not proof of fraud — final review remains with the investigator."
    )


def generate_explanation(
    company_name: str,
    cin: str,
    status: str,
    risk_score: float,
    reasons: list[str],
    evidence: dict,
) -> dict:
    """
    Generate a plain-English explanation using Gemini API if GEMINI_API_KEY
    is set in .env; otherwise return the built-in template explanation.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    if not api_key:
        return {
            "text": build_fallback_explanation(
                company_name, cin, status, risk_score, reasons, evidence
            ),
            "source": "fallback_template",
        }

    prompt = (
        "You are an MCA-21 corporate compliance assistant. "
        "Write one concise, plain-English paragraph (3-4 sentences) explaining "
        "why this company was screened as below. Use ONLY the provided evidence "
        "and do not invent any facts. End by noting this is preliminary screening, "
        "not proof of fraud.\n\n"
        f"Company: {company_name} ({cin})\n"
        f"Status: {status}\n"
        f"Risk Score: {risk_score}\n"
        f"Triggered Rules: {reasons}\n"
        f"Evidence JSON: {json.dumps(evidence)}"
    )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            text = body["candidates"][0]["content"]["parts"][0]["text"].strip()
            return {"text": text, "source": "gemini"}
    except (urllib.error.URLError, KeyError, IndexError, TimeoutError):
        return {
            "text": build_fallback_explanation(
                company_name, cin, status, risk_score, reasons, evidence
            ),
            "source": "fallback_template",
        }
