
from agents.risk_rule_engine import evaluate_risk


company = {"capital_ratio": 5}
director_data = {}
address_clear = {"shared_count": 1, "evaluated": True}
address_shared = {"shared_count": 11, "evaluated": True}


def test_no_trigger():
    result = evaluate_risk(company, director_data, address_clear)
    assert result["status"] == "NOT FLAGGED"
    assert result["indicators"] == []


def test_capital_rule():
    result = evaluate_risk(
        {"capital_ratio": 20},
        director_data,
        address_clear,
    )
    assert result["status"] == "FLAGGED"
    assert "CAPITAL_ANOMALY" in result["indicators"]


def test_address_rule():
    result = evaluate_risk(company, director_data, address_shared)
    assert result["status"] == "FLAGGED"
    assert "SHARED_REGISTERED_ADDRESS" in result["indicators"]


def test_both_rules():
    result = evaluate_risk(
        {"capital_ratio": 20},
        director_data,
        address_shared,
    )
    assert result["status"] == "FLAGGED"
    assert len(result["indicators"]) == 2


def test_insufficient_data():
    result = evaluate_risk(
        {"capital_ratio": None},
        director_data,
        {"shared_count": None, "evaluated": False},
    )
    assert result["status"] == "INSUFFICIENT DATA"


if __name__ == "__main__":
    test_no_trigger()
    test_capital_rule()
    test_address_rule()
    test_both_rules()
    test_insufficient_data()

    print("PASS: All 5 risk engine tests passed.")
