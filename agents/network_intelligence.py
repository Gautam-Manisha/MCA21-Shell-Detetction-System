
from decimal import Decimal

from db.connection import get_db_connection


def _json_safe(value):
    """Convert database values into JSON-compatible values."""
    if isinstance(value, Decimal):
        return float(value)
    return value


def get_company_network(cin: str) -> dict:
    """
    Build a direct corporate relationship graph for one company.

    Includes:
    - Company-director relationships
    - Shared building/address relationships
    - Direct parent-child ownership relationships

    This function returns direct relationships only; it does not
    perform multi-hop graph traversal.
    """

    if not isinstance(cin, str) or not cin.strip():
        return {
            "cin": cin,
            "data_mode": "synthetic_demo",
            "nodes": [],
            "edges": [],
            "summary": {},
            "errors": ["A valid CIN is required."],
        }

    cin = cin.strip().upper()
    nodes = {}
    edges = {}
    errors = []

    def add_node(node_id: str, node_type: str, **attributes):
        nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            **attributes,
        }

    def add_edge(
        edge_id: str,
        source: str,
        target: str,
        relationship_type: str,
        **attributes,
    ):
        edges[edge_id] = {
            "id": edge_id,
            "source": source,
            "target": target,
            "relationship_type": relationship_type,
            **attributes,
        }

    with get_db_connection() as conn:
        with conn.cursor() as cursor:

            # 1. Find the selected company.
            cursor.execute(
                """
                SELECT
                    cin,
                    company_name,
                    company_status,
                    address_key,
                    building_key
                FROM public.companies
                WHERE UPPER(TRIM(cin)) = %s
                LIMIT 1;
                """,
                (cin,),
            )
            company_row = cursor.fetchone()

            if company_row is None:
                return {
                    "cin": cin,
                    "data_mode": "synthetic_demo",
                    "nodes": [],
                    "edges": [],
                    "summary": {
                        "companies": 0,
                        "directors": 0,
                        "addresses": 0,
                        "ownership_links": 0,
                    },
                    "errors": ["Company record not found."],
                }

            _, _, _, address_key, company_building_key = company_row

            target_company_id = f"company:{cin}"
            related_cins = {cin}

            # 2. Find the selected company's directors.
            cursor.execute(
                """
                SELECT DISTINCT
                    din,
                    director_name,
                    designation,
                    active
                FROM public.company_directors
                WHERE UPPER(TRIM(cin)) = %s
                  AND din IS NOT NULL;
                """,
                (cin,),
            )
            target_directors = cursor.fetchall()

            director_ids = {
                row[0] for row in target_directors if row[0]
            }

            # Find all companies linked to those directors.
            director_company_rows = []

            if director_ids:
                cursor.execute(
                    """
                    SELECT DISTINCT
                        UPPER(TRIM(cin)) AS cin,
                        din,
                        director_name,
                        designation,
                        active
                    FROM public.company_directors
                    WHERE din = ANY(%s)
                      AND cin IS NOT NULL;
                    """,
                    (list(director_ids),),
                )
                director_company_rows = cursor.fetchall()

                related_cins.update(
                    row[0]
                    for row in director_company_rows
                    if row[0]
                )

            # 3. Find companies sharing the selected company's building.
            cursor.execute(
                """
                SELECT building_key
                FROM public.building_mapping
                WHERE UPPER(TRIM(cin)) = %s
                LIMIT 1;
                """,
                (cin,),
            )
            mapping_row = cursor.fetchone()

            building_key = (
                mapping_row[0]
                if mapping_row and mapping_row[0]
                else company_building_key
            )

            shared_address_cins = set()

            if building_key:
                cursor.execute(
                    """
                    SELECT DISTINCT UPPER(TRIM(cin))
                    FROM public.building_mapping
                    WHERE building_key = %s
                      AND cin IS NOT NULL;
                    """,
                    (building_key,),
                )
                shared_address_cins = {
                    row[0] for row in cursor.fetchall() if row[0]
                }
                related_cins.update(shared_address_cins)

            # 4. Find direct ownership links to or from this company.
            cursor.execute(
                """
                SELECT
                    parent_cin,
                    child_cin,
                    ownership_pct,
                    relationship_type,
                    source_type,
                    is_synthetic
                FROM public.company_ownership
                WHERE UPPER(TRIM(parent_cin)) = %s
                   OR UPPER(TRIM(child_cin)) = %s;
                """,
                (cin, cin),
            )
            ownership_rows = cursor.fetchall()

            for parent_cin, child_cin, *_ in ownership_rows:
                if parent_cin:
                    related_cins.add(parent_cin.strip().upper())
                if child_cin:
                    related_cins.add(child_cin.strip().upper())

            # 5. Load company details for all discovered CINs.
            cursor.execute(
                """
                SELECT
                    UPPER(TRIM(cin)) AS cin,
                    company_name,
                    company_status
                FROM public.companies
                WHERE UPPER(TRIM(cin)) = ANY(%s);
                """,
                (list(related_cins),),
            )
            company_rows = cursor.fetchall()

            known_cins = set()

            for company_cin, name, status in company_rows:
                if not company_cin:
                    continue

                company_cin = company_cin.strip().upper()
                known_cins.add(company_cin)

                add_node(
                    f"company:{company_cin}",
                    "company",
                    cin=company_cin,
                    name=name,
                    company_status=status,
                    is_synthetic=True,
                )

            # 6. Add director nodes and company-director edges.
            for company_cin, din, name, designation, active in (
                director_company_rows
            ):
                if not company_cin or not din:
                    continue

                company_cin = company_cin.strip().upper()
                director_node_id = f"director:{din}"

                add_node(
                    director_node_id,
                    "director",
                    din=din,
                    name=name,
                    is_synthetic=True,
                )

                if company_cin in known_cins:
                    add_edge(
                        f"director-link:{company_cin}:{din}",
                        f"company:{company_cin}",
                        director_node_id,
                        "HAS_DIRECTOR",
                        designation=designation,
                        active=active,
                        source_table="company_directors",
                        is_synthetic=True,
                    )

            # 7. Add the shared-address node and its company links.
            if building_key:
                address_node_id = f"address:{building_key}"

                add_node(
                    address_node_id,
                    "address",
                    building_key=building_key,
                    normalized_address=address_key,
                    is_synthetic=True,
                )

                for related_cin in shared_address_cins:
                    if related_cin in known_cins:
                        add_edge(
                            f"address-link:{related_cin}:{building_key}",
                            f"company:{related_cin}",
                            address_node_id,
                            "REGISTERED_AT",
                            source_table="building_mapping",
                            is_synthetic=True,
                        )

                        # 8. Add direct ownership edges.
            for (
                parent_cin,
                child_cin,
                ownership_pct,
                relationship_type,
                source_type,
                is_synthetic,
            ) in ownership_rows:

                if not parent_cin or not child_cin:
                    continue

                parent_cin = parent_cin.strip().upper()
                child_cin = child_cin.strip().upper()

                if (
                    parent_cin not in known_cins
                    or child_cin not in known_cins
                ):
                    continue

                add_edge(
                    edge_id=f"ownership:{parent_cin}:{child_cin}",
                    source=f"company:{parent_cin}",
                    target=f"company:{child_cin}",
                    relationship_type="OWNS",
                    ownership_pct=_json_safe(ownership_pct),
                    ownership_relationship_type=relationship_type,
                    source_type=source_type,
                    is_synthetic=is_synthetic,
                    source_table="company_ownership",
                )

    # Count only companies, directors and addresses that were added.
    company_count = sum(
        node["type"] == "company" for node in nodes.values()
    )
    director_count = sum(
        node["type"] == "director" for node in nodes.values()
    )
    address_count = sum(
        node["type"] == "address" for node in nodes.values()
    )
    ownership_count = sum(
        edge["relationship_type"] == "OWNS"
        for edge in edges.values()
    )

    return {
        "cin": cin,
        "data_mode": "synthetic_demo",
        "nodes": list(nodes.values()),
        "edges": list(edges.values()),
        "summary": {
            "companies": company_count,
            "directors": director_count,
            "addresses": address_count,
            "ownership_links": ownership_count,
        },
        "errors": errors,
        "disclaimer": (
            "This graph uses synthetic demonstration relationships. "
            "It is not verified evidence of real-world relationships "
            "or wrongdoing."
        ),
    }
