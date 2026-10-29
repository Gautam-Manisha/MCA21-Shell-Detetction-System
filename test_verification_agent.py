
from agents.verification_agent import verify_analysis


def main():
    # Test 1: Complete company, no indicators
    company = {
        "cin": "TESTCIN001",
        "company_name": "Example Company",
    }

    clean_result = {
        "status": "NOT FLAGGED",
        "indicators": [],
        "evidence": {},
        "missing_data": [],
    }

    result = verify_analysis(company, clean_result)
    assert result["status"] == "NOT FLAGGED"
    print("PASS: Complete clean case.")

    # Test 2: Missing capital data
    incomplete_result = {
        "status": "INSUFFICIENT DATA",
        "indicators": [],
        "evidence": {},
        "missing_data": ["capital_ratio"],
    }

    result = verify_analysis(company, incomplete_result)
    assert result["status"] == "INSUFFICIENT DATA"
    print("PASS: Missing data handled correctly.")

    # Test 3: Triggered indicator with valid evidence
    flagged_result = {
        "status": "FLAGGED",
        "indicators": ["CAPITAL_ANOMALY"],
        "evidence": {
            "CAPITAL_ANOMALY": {
                "value": 20,
                "threshold": 10,
            }
        },
        "missing_data": [],
    }

    result = verify_analysis(company, flagged_result)
    assert result["status"] == "FLAGGED"
    assert result["verified"] is True
    print("PASS: Triggered indicator verified.")

    # Test 4: Triggered indicator without evidence
    invalid_result = {
        "status": "FLAGGED",
        "indicators": ["CAPITAL_ANOMALY"],
        "evidence": {},
        "missing_data": [],
    }

    result = verify_analysis(company, invalid_result)
    assert result["status"] == "INSUFFICIENT DATA"
    assert result["verified"] is False
    print("PASS: Missing evidence detected.")

    print("\nAll 4 verification tests passed.")


if __name__ == "__main__":
    main()
