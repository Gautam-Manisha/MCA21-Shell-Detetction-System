
from db.connection import get_db_connection


def get_company(cin: str) -> dict | None:
    """
    Fetch a company from PostgreSQL using its CIN.

    Returns:
        dict: Company details if the CIN exists.
        None: If the CIN is not found.
    """
    if not isinstance(cin, str) or not cin.strip():
        return None

    cin = cin.strip().upper()

    query = """
        SELECT *
        FROM companies
        WHERE UPPER(TRIM(cin)) = %s
        LIMIT 1;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (cin,))
            row = cursor.fetchone()

            if row is None:
                return None

            columns = [
                description.name
                for description in cursor.description
            ]

            return dict(zip(columns, row))
