
def verify_analysis(
    company: dict,
    risk_result: dict,
) -> dict:
    """
    Validate company data and the risk engine output.
    Missing data is not treated as a risk indicator.
    """

    missing_data = list(risk_result.get("missing_data", []))
    indicators = risk_result.get("indicators", [])
    evidence = risk_result.get("evidence", {})

    # Check essential company information
    if not company.get("cin"):
        if "cin" not in missing_data:
            missing_data.append("cin")

    if not company.get("company_name"):
        if "company_name" not in missing_data:
            missing_data.append("company_name")

    # Every triggered indicator must have evidence
    invalid_evidence = []

    for indicator in indicators:
        indicator_evidence = evidence.get(indicator)

        if not isinstance(indicator_evidence, dict):
            invalid_evidence.append(indicator)
        elif indicator_evidence.get("value") is None:
            invalid_evidence.append(indicator)

    # Determine the final status
    if indicators:
        status = "FLAGGED"
    elif missing_data:
        status = "INSUFFICIENT DATA"
    else:
        status = risk_result.get("status", "INSUFFICIENT DATA")

    # Evidence problems must never be silently accepted
    if invalid_evidence:
        status = "INSUFFICIENT DATA"

    return {
        "status": status,
        "verified": not invalid_evidence,
        "indicators": indicators,
        "evidence": evidence,
        "missing_data": missing_data,
        "invalid_evidence": invalid_evidence,
        "review_required": status == "FLAGGED",
        "disclaimer": (
            "This is a rule-based screening result, not proof "
            "of shell-company status or fraud."
        ),
    }
 