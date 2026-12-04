import re
from rapidfuzz import fuzz
from db.connection import get_connection


def normalize_text(value: str) -> str:
    """Lowercase, remove punctuation, and collapse extra spaces."""
    if not value:
        return ""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", value.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def find_similar_clusters(
    items: list[dict],
    label_key: str,
    id_key: str,
    threshold: int = 82,
) -> list[dict]:
    """
    Group records whose normalized text similarity (token_sort_ratio)
    meets the threshold, but whose exact raw strings or IDs differ.
    """
    clusters = []
    visited = set()

    for i, base in enumerate(items):
        if i in visited:
            continue

        base_norm = normalize_text(base.get(label_key, ""))
        if not base_norm:
            continue

        matches = []
        for j in range(i + 1, len(items)):
            if j in visited:
                continue

            other = items[j]
            other_norm = normalize_text(other.get(label_key, ""))
            if not other_norm:
                continue

            score = fuzz.token_sort_ratio(base_norm, other_norm)
            if score >= threshold:
                visited.add(j)
                matches.append({
                    "id": other.get(id_key),
                    "raw_value": other.get(label_key),
                    "similarity": round(score, 1),
                })

        if matches:
            visited.add(i)
            clusters.append({
                "canonical_value": base.get(label_key),
                "canonical_id": base.get(id_key),
                "variants": matches,
            })

    return clusters


def run_entity_resolution(threshold: int = 82) -> dict:
    """
    Scan PostgreSQL directors and company addresses for near-duplicate
    name/address variants using fuzzy string matching.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT din, director_name
                FROM public.company_directors
                WHERE director_name IS NOT NULL AND din IS NOT NULL
                ORDER BY director_name;
                """
            )
            director_rows = [
                {"din": row[0], "name": row[1]}
                for row in cur.fetchall()
            ]

            cur.execute(
                """
                SELECT UPPER(TRIM(cin)), registered_office_address
                FROM public.companies
                WHERE registered_office_address IS NOT NULL
                ORDER BY cin;
                """
            )
            address_rows = [
                {"cin": row[0], "address": row[1]}
                for row in cur.fetchall()
            ]

    director_clusters = find_similar_clusters(
        director_rows, label_key="name", id_key="din", threshold=threshold
    )
    address_clusters = find_similar_clusters(
        address_rows, label_key="address", id_key="cin", threshold=threshold
    )

    return {
        "threshold": threshold,
        "directors_scanned": len(director_rows),
        "addresses_scanned": len(address_rows),
        "director_clusters": director_clusters,
        "address_clusters": address_clusters,
    }
