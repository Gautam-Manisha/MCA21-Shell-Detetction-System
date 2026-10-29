
from agents.address_entity import get_address_exposure


def main():
    # Real CIN from your database output
    cin = "U45201UP2005PTC029728"

    result = get_address_exposure(cin)
    print("Address exposure:", result)

    assert result["evaluated"] is True
    assert result["shared_count"] == 72
    assert result["building_company_count"] == 293

    print("PASS: Precomputed address counts verified.")

    # Test an unknown CIN
    missing = get_address_exposure("FAKE-CIN-123456")
    assert missing["evaluated"] is False

    print("PASS: Unknown CIN handled correctly.")


if __name__ == "__main__":
    main()
