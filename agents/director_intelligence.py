
from db.connection import get_db_connection


def get_company_directors(cin: str) -> list[dict]:
    """Return director records mapped to a company CIN."""

    if not isinstance(cin, str) or not cin.strip():
        return []

    query = """
        SELECT DISTINCT
            din,
            director_name,
            designation,
            active
        FROM public.company_directors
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

            return [
                dict(zip(columns, row))
                for row in rows
            ]


def get_director_exposure(
    director_ids: list[str],
    current_cin: str | None = None,
) -> dict:
    """
    Return director exposure and connected company details.

    other_company_count excludes the current company when
    that company is present in the director's company records.
    """

    if not director_ids:
        return {}

    unique_ids = list(dict.fromkeys(
        din.strip()
        for din in director_ids
        if isinstance(din, str) and din.strip()
    ))

    if not unique_ids:
        return {}

    query = """
        SELECT
            cd.din,
            MAX(cd.director_name) AS director_name,
            COUNT(DISTINCT UPPER(TRIM(cd.cin))) AS total_company_count,
            ARRAY_AGG(DISTINCT UPPER(TRIM(cd.cin)))
                AS connected_company_cins
        FROM public.company_directors AS cd
        WHERE cd.din = ANY(%s)
          AND cd.cin IS NOT NULL
        GROUP BY cd.din;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (unique_ids,))
            rows = cursor.fetchall()

    result = {}

    for din, name, total_count, company_cins in rows:
        normalized_cins = sorted({
            value.strip().upper()
            for value in (company_cins or [])
            if isinstance(value, str) and value.strip()
        })

        current_normalized = (
            current_cin.strip().upper()
            if isinstance(current_cin, str) and current_cin.strip()
            else None
        )

        other_count = len(normalized_cins)

        if current_normalized in normalized_cins:
            other_count = max(0, other_count - 1)

        other_cins = [
            company_cin
            for company_cin in normalized_cins
            if company_cin != current_normalized
        ]

        result[din] = {
            "name": name,
            "total_company_count": len(normalized_cins),
            "other_company_count": other_count,
            "connected_company_cins": other_cins,
        }

    # Fetch company names for the connected CINs.
    all_connected_cins = sorted({
        company_cin
        for director in result.values()
        for company_cin in director["connected_company_cins"]
    })

    company_names = {}

    if all_connected_cins:
        company_query = """
            SELECT
                UPPER(TRIM(cin)) AS cin,
                MAX(company_name) AS company_name
            FROM public.companies
            WHERE UPPER(TRIM(cin)) = ANY(%s)
            GROUP BY UPPER(TRIM(cin));
        """

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(company_query, (all_connected_cins,))
                for company_cin, company_name in cursor.fetchall():
                    company_names[company_cin] = company_name

    for director in result.values():
        director["connected_companies"] = [
            {
                "cin": company_cin,
                "company_name": company_names.get(company_cin),
            }
            for company_cin in director["connected_company_cins"]
        ]

        # Keep CIN-only field as well for easy graph construction.
        # Remove it if your frontend only needs connected_companies.

    return result
