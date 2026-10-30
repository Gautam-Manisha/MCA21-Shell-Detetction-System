
from db.connection import get_db_connection


def get_ownership_exposure(cin: str) -> dict:
    """Return parent and subsidiary relationships for a company."""

    if not isinstance(cin, str) or not cin.strip():
        return {
            "parent_companies": [],
            "subsidiary_companies": [],
            "evaluated": False,
        }

    cin = cin.strip().upper()

    query = """
        SELECT
            parent_cin,
            child_cin,
            ownership_pct,
            relationship_type,
            source_type,
            is_synthetic
        FROM public.company_ownership
        WHERE UPPER(TRIM(parent_cin)) = %s
           OR UPPER(TRIM(child_cin)) = %s
        ORDER BY parent_cin, child_cin;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (cin, cin))
            rows = cursor.fetchall()

            columns = [
                description.name
                for description in cursor.description
            ]

    parent_companies = []
    subsidiary_companies = []

    for row in rows:
        record = dict(zip(columns, row))

        if record["child_cin"].strip().upper() == cin:
            parent_companies.append({
                "parent_cin": record["parent_cin"],
                "ownership_pct": record["ownership_pct"],
                "relationship_type": record["relationship_type"],
                "is_synthetic": record["is_synthetic"],
            })

        if record["parent_cin"].strip().upper() == cin:
            subsidiary_companies.append({
                "child_cin": record["child_cin"],
                "ownership_pct": record["ownership_pct"],
                "relationship_type": record["relationship_type"],
                "is_synthetic": record["is_synthetic"],
            })

    return {
        "parent_companies": parent_companies,
        "subsidiary_companies": subsidiary_companies,
        "evaluated": True,
    }
