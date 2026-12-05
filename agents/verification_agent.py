def verify_signals(
    rule_result: dict,
    ml_result: dict,
    graph_analytics: dict,
) -> dict:
    """
    Cross-check Rule Engine, ML Risk Probability, and Graph Analytics
    to reduce false positives and produce a Verification Confidence Score.
    """
    rule_status = rule_result.get("status", "INSUFFICIENT DATA")
    reasons = rule_result.get("reasons", [])
    ml_prob = ml_result.get("ml_probability", 0.0)
    ml_flagged = ml_result.get("ml_predicted_flag", False)
    has_cycle = graph_analytics.get("has_circular_ownership", False)

    if rule_status == "INSUFFICIENT DATA":
        return {
            "verified_status": "INSUFFICIENT DATA",
            "confidence_score": 35.0,
            "signal_agreement": "INSUFFICIENT_DATA",
            "verification_note": "Required registry fields are missing; held for manual verification.",
        }

    rule_flagged = rule_status == "FLAGGED"

    if rule_flagged and (ml_flagged or has_cycle):
        confidence = min(98.0, 65.0 + len(reasons) * 8.0 + (ml_prob * 0.15))
        return {
            "verified_status": "FLAGGED",
            "confidence_score": round(confidence, 1),
            "signal_agreement": "AGREE_FLAGGED",
            "verification_note": "Both deterministic rules and ML/graph signals agree on elevated risk.",
        }

    if rule_flagged and not ml_flagged:
        confidence = max(55.0, 50.0 + len(reasons) * 10.0)
        return {
            "verified_status": "FLAGGED",
            "confidence_score": round(confidence, 1),
            "signal_agreement": "PARTIAL_SIGNAL",
            "verification_note": "Rule engine triggered, while ML probability is moderate; verify manually.",
        }

    if not rule_flagged and ml_flagged:
        return {
            "verified_status": "NOT FLAGGED",
            "confidence_score": 58.0,
            "signal_agreement": "PARTIAL_SIGNAL",
            "verification_note": "No deterministic rule fired, though ML score is elevated; monitor.",
        }

    # Both clean
    confidence = round(max(75.0, 95.0 - (ml_prob * 0.4)), 1)
    return {
        "verified_status": "NOT FLAGGED",
        "confidence_score": confidence,
        "signal_agreement": "AGREE_CLEAN",
        "verification_note": "Both deterministic rules and ML scorer indicate low risk.",
    }
