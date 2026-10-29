
from db.connection import get_db_connection


def get_company_directors(cin: str) -> list[dict]:
    """Return director records mapped to a company CIN."""

    if not isinstance(cin, str) or not cin.strip():
        return []

    query = """
        SELECT DISTINCT din, director_name, designation, active
        FROM company_directors
        WHERE UPPER(TRIM(cin)) = %s
          AND din IS NOT NULL
        ORDER BY din;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (cin.strip().upper(),))
            rows = cursor.fetchall()

            columns = [
                description.name
                for description in cursor.description
            ]

            return [dict(zip(columns, row)) for row in rows]


def get_director_exposure(
    director_ids: list[str],
    current_cin: str | None = None,
) -> dict:
    """
    Count distinct companies associated with each director DIN.

    other_company_count excludes the company currently being analysed.
    """

    if not director_ids:
        return {}

    unique_ids = list(dict.fromkeys(
        din.strip() for din in director_ids
        if isinstance(din, str) and din.strip()
    ))

    if not unique_ids:
        return {}

    query = """
        SELECT
            din,
            MAX(director_name) AS director_name,
            COUNT(DISTINCT cin) AS total_company_count
        FROM company_directors
        WHERE din = ANY(%s)
        GROUP BY din;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (unique_ids,))
            rows = cursor.fetchall()

    result = {}

    for din, name, total_count in rows:
        other_count = total_count

        if current_cin and any(
            row_cin == current_cin.strip().upper()
            for row_cin in _get_director_cins(din)
        ):
            other_count = max(0, total_count - 1)

        result[din] = {
            "name": name,
            "total_company_count": total_count,
            "other_company_count": other_count,
        }

    return result


def _get_director_cins(din: str) -> list[str]:
    """Return distinct company CINs for one DIN."""

    query = """
        SELECT DISTINCT cin
        FROM company_directors
        WHERE din = %s;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (din,))
            return [row[0].strip().upper() for row in cursor.fetchall()]
