
def evaluate_risk(
    company: dict,
    director_data: dict | None,
    address_data: dict,
) -> dict:
    """
    Apply project-specific screening rules.
    This function does not access the database.
    """

    indicators = []
    evidence = {}
    evaluated_rules = 0
    missing_data = []

    # Rule 1: Capital anomaly
    capital_ratio = company.get("capital_ratio")
    if capital_ratio is None:
        authorized = company.get("authorized_capital")
        paid_up = company.get("paid_up_capital")
        if authorized is not None and paid_up is not None:
            try:
                paid_up_float = float(paid_up)
                if paid_up_float > 0:
                    capital_ratio = round(float(authorized) / paid_up_float, 2)
            except (ValueError, TypeError, ZeroDivisionError):
                capital_ratio = None

    if capital_ratio is not None:
        evaluated_rules += 1

        if float(capital_ratio) > 10:
            indicators.append("CAPITAL_ANOMALY")
            evidence["CAPITAL_ANOMALY"] = {
                "value": float(capital_ratio),
                "threshold": 10,
                "reason": "Capital ratio exceeds the project threshold.",
            }
    else:
        missing_data.append("capital_ratio")

    # Rule 2: Shared exact normalized address
    address_count = address_data.get("shared_count")

    if address_data.get("evaluated") and address_count is not None:
        evaluated_rules += 1

        if address_count > 10:
            indicators.append("SHARED_REGISTERED_ADDRESS")
            evidence["SHARED_REGISTERED_ADDRESS"] = {
                "value": address_count,
                "threshold": 10,
                "reason": (
                    "More than 10 companies share the exact "
                    "normalized address."
                ),
            }
    else:
        missing_data.append("address_count")

    # Director exposure is informational only in this MVP.
    director_summary = director_data or {}

    # Final status
    if indicators:
        status = "FLAGGED"
    elif evaluated_rules == 0:
        status = "INSUFFICIENT DATA"
    elif missing_data:
        status = "INSUFFICIENT DATA"
    else:
        status = "NOT FLAGGED"

    return {
        "status": status,
        "indicators": indicators,
        "evidence": evidence,
        "missing_data": missing_data,
        "director_information": director_summary,
        "review_required": status == "FLAGGED",
        "disclaimer": (
            "Project-specific screening result; this is not proof "
            "that the company is a shell company or has committed fraud."
        ),
    }
