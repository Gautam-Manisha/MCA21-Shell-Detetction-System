
from datetime import datetime, timezone


def generate_report(
    cin: str,
    company: dict | None,
    director_data: dict,
    address_data: dict,
    verification: dict,
    ownership_data: dict | None = None,
) -> dict:
    """Generate the final company screening report."""

    if company is None:
        return {
            "cin": cin,
            "status": "INSUFFICIENT DATA",
            "message": "Company CIN was not found in the database.",
            "ownership_analysis": ownership_data or {
                "parent_companies": [],
                "subsidiary_companies": [],
                "evaluated": False,
            },
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    return {
        "cin": cin,
        "company": {
            "company_name": company.get("company_name"),
            "company_status": company.get("company_status"),
            "registration_date": (
                str(company.get("registration_date"))
                if company.get("registration_date")
                else None
            ),
            "authorized_capital": (
                str(company.get("authorized_capital"))
                if company.get("authorized_capital") is not None
                else None
            ),
            "paid_up_capital": (
                str(company.get("paid_up_capital"))
                if company.get("paid_up_capital") is not None
                else None
            ),
            "registered_office_address": company.get(
                "registered_office_address"
            ),
        },
        "status": verification["status"],
        "review_required": verification.get("review_required", False),
        "indicators": verification.get("indicators", []),
        "evidence": verification.get("evidence", {}),
        "missing_data": verification.get("missing_data", []),
        "director_information": director_data,
        "address_analysis": address_data,
        "ownership_analysis": ownership_data or {
            "parent_companies": [],
            "subsidiary_companies": [],
            "evaluated": False,
        },
        "disclaimer": verification.get("disclaimer"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
