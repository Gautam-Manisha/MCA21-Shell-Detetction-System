
from agents.company_intelligence import get_company
from agents.director_intelligence import (
    get_company_directors,
    get_director_exposure,
)


def test_director_intelligence():
    # Use a real company already present in your database.
    cin = "AAA-0034"

    company = get_company(cin)
    assert company is not None, "Test company was not found"

    directors = get_company_directors(cin)
    print("Directors found:", len(directors))
    assert len(directors) > 0, "Expected directors for test company"

    director_ids = [d["din"] for d in directors]
    exposure = get_director_exposure(
        director_ids,
        current_cin=cin,
    )

    for din, details in exposure.items():
        print(f"\nDIN: {din}")
        print("Name:", details["name"])
        print("Total companies:", details["total_company_count"])
        print("Other companies:", details["other_company_count"])

    print("\nPASS: Director analysis executed successfully.")

    result = get_director_exposure(["SYN00001"])
    assert "SYN00001" in result
    assert result["SYN00001"]["total_company_count"] >= 2
    print("PASS: Multiple-company exposure verified.")


if __name__ == "__main__":
    test_director_intelligence()

