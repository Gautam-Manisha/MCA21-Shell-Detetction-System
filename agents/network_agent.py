from db.connection import get_connection


def get_company_network(cin: str) -> dict:
    """
    Build a 1-hop relationship graph around a company CIN using PostgreSQL.

    Returns nodes and edges for:
    - Target company
    - Directors and other companies they sit on
    - Shared building/address cluster (capped at 15 neighbors for clean UI)
    - Direct parent and subsidiary companies
    """
    clean_cin = (cin or "").strip().upper()
    if not clean_cin:
        return {"cin": clean_cin, "nodes": [], "edges": [], "error": "Invalid CIN"}

    nodes = {}
    edges = {}

    def add_node(node_id: str, node_type: str, label: str, **extra):
        if node_id not in nodes:
            nodes[node_id] = {"id": node_id, "type": node_type, "label": label, **extra}

    def add_edge(source: str, target: str, rel_type: str, label: str = ""):
        edge_id = f"{source}->{rel_type}->{target}"
        if edge_id not in edges:
            edges[edge_id] = {
                "id": edge_id,
                "source": source,
                "target": target,
                "relationship": rel_type,
                "label": label or rel_type,
            }

    with get_connection() as conn:
        with conn.cursor() as cur:
            # 1. Fetch target company
            cur.execute(
                """
                SELECT cin, company_name, company_status, building_key, address_key
                FROM public.companies
                WHERE UPPER(TRIM(cin)) = %s
                LIMIT 1;
                """,
                (clean_cin,),
            )
            row = cur.fetchone()
            if row is None:
                return {"cin": clean_cin, "nodes": [], "edges": [], "error": "Company not found"}

            _, comp_name, comp_status, bldg_key, addr_key = row
            target_id = f"company:{clean_cin}"
            add_node(
                target_id,
                "company",
                comp_name or clean_cin,
                cin=clean_cin,
                status=comp_status,
                is_target=True,
            )

            # 2. Fetch directors and their other companies
            cur.execute(
                """
                SELECT DISTINCT din, director_name
                FROM public.company_directors
                WHERE UPPER(TRIM(cin)) = %s AND din IS NOT NULL;
                """,
                (clean_cin,),
            )
            target_directors = cur.fetchall()

            for din, d_name in target_directors:
                dir_id = f"director:{din}"
                add_node(dir_id, "director", d_name or din, din=din)
                add_edge(dir_id, target_id, "DIRECTOR_OF", "Director")

                cur.execute(
                    """
                    SELECT DISTINCT UPPER(TRIM(cd.cin)), c.company_name, c.company_status
                    FROM public.company_directors cd
                    LEFT JOIN public.companies c ON UPPER(TRIM(c.cin)) = UPPER(TRIM(cd.cin))
                    WHERE cd.din = %s AND UPPER(TRIM(cd.cin)) <> %s
                    LIMIT 10;
                    """,
                    (din, clean_cin),
                )
                for other_cin, other_name, other_status in cur.fetchall():
                    other_id = f"company:{other_cin}"
                    add_node(
                        other_id,
                        "company",
                        other_name or other_cin,
                        cin=other_cin,
                        status=other_status,
                        is_target=False,
                    )
                    add_edge(dir_id, other_id, "DIRECTOR_OF", "Director")

            # 3. Fetch shared building/address neighbors
            shared_key = bldg_key or addr_key
            if shared_key:
                addr_id = f"address:{shared_key}"
                add_node(addr_id, "address", shared_key)
                add_edge(target_id, addr_id, "REGISTERED_AT", "Registered At")

                cur.execute(
                    """
                    SELECT UPPER(TRIM(cin)), company_name, company_status
                    FROM public.companies
                    WHERE (building_key = %s OR address_key = %s)
                      AND UPPER(TRIM(cin)) <> %s
                    LIMIT 12;
                    """,
                    (shared_key, shared_key, clean_cin),
                )
                for nbr_cin, nbr_name, nbr_status in cur.fetchall():
                    nbr_id = f"company:{nbr_cin}"
                    add_node(
                        nbr_id,
                        "company",
                        nbr_name or nbr_cin,
                        cin=nbr_cin,
                        status=nbr_status,
                        is_target=False,
                    )
                    add_edge(nbr_id, addr_id, "REGISTERED_AT", "Registered At")

            # 4. Fetch direct parent/subsidiary ownership links
            cur.execute(
                """
                SELECT
                    o.parent_cin, o.child_cin, o.ownership_pct,
                    p.company_name AS parent_name, c.company_name AS child_name
                FROM public.company_ownership o
                LEFT JOIN public.companies p ON UPPER(TRIM(p.cin)) = UPPER(TRIM(o.parent_cin))
                LEFT JOIN public.companies c ON UPPER(TRIM(c.cin)) = UPPER(TRIM(o.child_cin))
                WHERE UPPER(TRIM(o.parent_cin)) = %s OR UPPER(TRIM(o.child_cin)) = %s;
                """,
                (clean_cin, clean_cin),
            )
            for p_cin, c_cin, pct, p_name, c_name in cur.fetchall():
                p_clean = p_cin.strip().upper()
                c_clean = c_cin.strip().upper()
                p_id = f"company:{p_clean}"
                c_id = f"company:{c_clean}"
                add_node(p_id, "company", p_name or p_clean, cin=p_clean, is_target=(p_clean == clean_cin))
                add_node(c_id, "company", c_name or c_clean, cin=c_clean, is_target=(c_clean == clean_cin))
                pct_label = f"Owns {float(pct):.0f}%" if pct is not None else "Owns"
                add_edge(p_id, c_id, "OWNS", pct_label)

    return {
        "cin": clean_cin,
        "nodes": list(nodes.values()),
        "edges": list(edges.values()),
        "summary": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
        },
    }
