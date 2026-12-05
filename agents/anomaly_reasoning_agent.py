import networkx as nx
from db.connection import get_connection


def analyze_company_graph(cin: str) -> dict:
    """
    Use NetworkX graph algorithms on PostgreSQL data to compute:
    1. Circular ownership cycles (A -> B -> C -> A)
    2. Connected component cluster size around the company
    3. Top hub directors/addresses by degree centrality
    """
    clean_cin = (cin or "").strip().upper()
    if not clean_cin:
        return {
            "circular_cycles": [],
            "cluster_size": 0,
            "company_count_in_cluster": 0,
            "top_hubs": [],
        }

    ownership_graph = nx.DiGraph()
    entity_graph = nx.Graph()

    with get_connection() as conn:
        with conn.cursor() as cur:
            # 1. Load ownership edges for cycle detection
            cur.execute(
                "SELECT UPPER(TRIM(parent_cin)), UPPER(TRIM(child_cin)) "
                "FROM public.company_ownership;"
            )
            for parent_cin, child_cin in cur.fetchall():
                if parent_cin and child_cin:
                    ownership_graph.add_edge(parent_cin, child_cin)
                    entity_graph.add_edge(f"company:{parent_cin}", f"company:{child_cin}")

            # 2. Load director-company edges
            cur.execute(
                "SELECT DISTINCT UPPER(TRIM(cin)), din, director_name "
                "FROM public.company_directors "
                "WHERE cin IS NOT NULL AND din IS NOT NULL;"
            )
            for c_cin, din, d_name in cur.fetchall():
                d_node = f"director:{din}"
                entity_graph.add_node(d_node, label=d_name or din, kind="director")
                entity_graph.add_edge(d_node, f"company:{c_cin}")

            # 3. Load shared building edges
            cur.execute(
                "SELECT UPPER(TRIM(cin)), building_key "
                "FROM public.companies "
                "WHERE building_key IS NOT NULL;"
            )
            for c_cin, b_key in cur.fetchall():
                b_node = f"address:{b_key}"
                entity_graph.add_node(b_node, label=b_key, kind="address")
                entity_graph.add_edge(f"company:{c_cin}", b_node)

    # Algorithm 1: Circular ownership cycles involving this CIN
    cycles_for_cin = []
    if clean_cin in ownership_graph:
        for cycle in nx.simple_cycles(ownership_graph):
            if clean_cin in cycle:
                cycles_for_cin.append(cycle + [cycle[0]])

    # Algorithm 2: Connected component cluster around this company
    target_node = f"company:{clean_cin}"
    cluster_nodes = set()
    if target_node in entity_graph:
        cluster_nodes = nx.node_connected_component(entity_graph, target_node)

    company_count = sum(1 for n in cluster_nodes if n.startswith("company:"))

    # Algorithm 3: Degree centrality on the company's local cluster
    top_hubs = []
    if cluster_nodes:
        subgraph = entity_graph.subgraph(cluster_nodes)
        centrality = nx.degree_centrality(subgraph)
        ranked = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
        for node_id, score in ranked:
            if node_id.startswith("director:") or node_id.startswith("address:"):
                attrs = subgraph.nodes[node_id]
                top_hubs.append({
                    "id": node_id,
                    "type": attrs.get("kind", "hub"),
                    "label": attrs.get("label", node_id),
                    "degree": subgraph.degree(node_id),
                    "centrality": round(score, 3),
                })
            if len(top_hubs) >= 3:
                break

    return {
        "circular_cycles": cycles_for_cin,
        "has_circular_ownership": len(cycles_for_cin) > 0,
        "cluster_size": len(cluster_nodes),
        "company_count_in_cluster": company_count,
        "top_hubs": top_hubs,
    }
