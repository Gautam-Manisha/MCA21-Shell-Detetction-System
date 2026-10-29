
from db.connection import get_db_connection


def get_address_exposure(cin: str) -> dict:
    """
    Retrieve precomputed address and building exposure
    for a company using its CIN.
    """

    if not isinstance(cin, str) or not cin.strip():
        return {
            "normalized_address": None,
            "shared_count": None,
            "building_key": None,
            "building_company_count": None,
            "evaluated": False,
        }

    query = """
        SELECT
            address_key,
            address_company_count,
            building_key,
            building_company_count
        FROM companies
        WHERE UPPER(TRIM(cin)) = %s
        LIMIT 1;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (cin.strip().upper(),))
            row = cursor.fetchone()

    if row is None:
        return {
            "normalized_address": None,
            "shared_count": None,
            "building_key": None,
            "building_company_count": None,
            "evaluated": False,
        }

    address_key, address_count, building_key, building_count = row

    return {
        "normalized_address": address_key,
        "shared_count": address_count,
        "building_key": building_key,
        "building_company_count": building_count,
        "evaluated": address_key is not None and address_count is not None,
    }
