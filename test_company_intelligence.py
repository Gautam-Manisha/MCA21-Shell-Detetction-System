
from agents.company_intelligence import get_company


KNOWN_CINS = [
    "AAA-0034",
    "AAA-0103",
    "AAA-0105",
]


def test_company_intelligence():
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
    test_company_intelligence()
