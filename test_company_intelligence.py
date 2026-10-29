
from agents.company_intelligence import get_company


# Replace these with 3 actual CINs from your database.
KNOWN_CINS = [
    "AAD-9470",
    "AAS-8224",
    "AAV-2177",
]


def main():
    for cin in KNOWN_CINS:
        company = get_company(cin)

        assert company is not None, f"Company not found: {cin}"
        assert company.get("cin"), "CIN field is missing"
        assert company.get("company_name"), "Company name is missing"

        print(f"\nCompany found: {company['company_name']}")
        print(f"CIN: {company['cin']}")
        print(f"Fields returned: {len(company)}")

    fake_cin = "ZZZ-9999"  # This CIN should not exist in your database.
    result = get_company(fake_cin)

    assert result is None, "Expected None for unknown CIN"

    print("\nPASS: Unknown CIN handled correctly.")


if __name__ == "__main__":
    main()
