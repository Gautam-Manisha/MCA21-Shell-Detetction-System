
import json
import sys
from decimal import Decimal

from agents.company_intelligence import get_company
from agents.director_intelligence import (
    get_company_directors,
    get_director_exposure,
)
from agents.address_entity import get_address_exposure
from agents.ownership_intelligence import get_ownership_exposure
from agents.risk_rule_engine import evaluate_risk
from agents.verification_agent import verify_analysis
from agents.report_generator import generate_report


def json_safe(value):
    """Convert database values into JSON-compatible values."""

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, dict):
        return {
            key: json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [json_safe(item) for item in value]

    if isinstance(value, tuple):
        return [json_safe(item) for item in value]

    return value


def analyze_company(cin: str) -> dict:
    """Run the full screening pipeline for a company CIN."""

    if not isinstance(cin, str) or not cin.strip():
        return generate_report(
            cin=str(cin or ""),
            company=None,
            director_data={},
            address_data={},
            verification={
                "status": "INSUFFICIENT DATA",
                "review_required": False,
                "indicators": [],
                "evidence": {},
                "missing_data": ["valid_cin"],
                "disclaimer": "A valid company identifier is required.",
            },
        )

    cin = cin.strip().upper()
    company = get_company(cin)

    if company is None:
        return generate_report(
            cin=cin,
            company=None,
            director_data={},
            address_data={},
            verification={
                "status": "INSUFFICIENT DATA",
                "review_required": False,
                "indicators": [],
                "evidence": {},
                "missing_data": ["company_record"],
                "disclaimer": (
                    "Company record not found; no risk conclusion made."
                ),
            },
            ownership_data={
                "parent_companies": [],
                "subsidiary_companies": [],
                "evaluated": False,
            },
        )

    # Step 1: Director intelligence
    directors = get_company_directors(cin)
    director_ids = [
        director["din"]
        for director in directors
        if director.get("din")
    ]

    director_data = get_director_exposure(
        director_ids,
        current_cin=cin,
    )

    # Step 2: Address intelligence
    address_data = get_address_exposure(cin)

    # Step 3: Ownership intelligence
    ownership_data = get_ownership_exposure(cin)

    # Step 4: Existing risk rules
    risk_result = evaluate_risk(
        company=company,
        director_data=director_data,
        address_data=address_data,
    )

    # Step 5: Verification
    verification = verify_analysis(company, risk_result)

    # Step 6: Generate the final report
    report = generate_report(
        cin=cin,
        company=company,
        director_data=director_data,
        address_data=address_data,
        verification=verification,
        ownership_data=ownership_data,
    )

    return json_safe(report)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <CIN>")
        sys.exit(1)

    cin = sys.argv[1].strip().upper()

    try:
        report = analyze_company(cin)
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except Exception as exc:
        print(f"Analysis failed: {exc}")
        sys.exit(1)
