
from agents.company_intelligence import get_company
from agents.director_intelligence import (
    get_company_directors,
    get_director_exposure,
)


def main():
    # Use a real company already present in your database.
    cin = "U24233UP2015PLC072322"

    company = get_company(cin)
    assert company is not None, "Test company was not found"

    directors = get_company_directors(cin)
    print("Directors found:", len(directors))

    if not directors:
        print(
            "No director mappings found for this CIN. "
            "This is not a risk indicator."
        )
        return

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


    from agents.director_intelligence import get_director_exposure

result = get_director_exposure(["10863614"])

print(result)

assert result["10863614"]["total_company_count"] == 2
print("PASS: Multiple-company exposure verified.")


if __name__ == "__main__":
    main()
