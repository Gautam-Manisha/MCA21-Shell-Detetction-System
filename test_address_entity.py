
from agents.address_entity import get_address_exposure


def test_address_entity():
    # Real CIN from database
    cin = "AAA-0034"

    result = get_address_exposure(cin)
    print("Address exposure:", result)

    assert result["evaluated"] is True
    assert result["shared_count"] == 12
    assert result["building_company_count"] == 12

    print("PASS: Precomputed address counts verified.")

    # Test an unknown CIN
    missing = get_address_exposure("FAKE-CIN-123456")
    assert missing["evaluated"] is False

    print("PASS: Unknown CIN handled correctly.")


if __name__ == "__main__":
    test_address_entity()
