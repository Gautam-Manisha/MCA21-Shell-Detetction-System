from vector_store.legal_rag import get_legal_index

RULE_TO_QUERY = {
    "SHARED_DIRECTOR": "SHARED_DIRECTOR proxy nominee director DIN cross directorship limit",
    "SHARED_ADDRESS": "SHARED_ADDRESS registered office mail-drop virtual office verification",
    "CAPITAL_MISMATCH": "CAPITAL_MISMATCH authorized capital paid-up capital layering fraud",
    "STRUCK_OFF_STATUS": "STRUCK_OFF_STATUS strike off inactive shell company",
    "CIRCULAR_OWNERSHIP": "CIRCULAR_OWNERSHIP beneficial ownership SBO 10% holding subsidiary",
}


def get_legal_citations(reasons: list[str], has_cycle: bool = False, top_k: int = 3) -> list[dict]:
    """Retrieve relevant Companies Act, 2013 clauses for triggered risk rules."""
    query_tokens = [RULE_TO_QUERY[r] for r in reasons if r in RULE_TO_QUERY]
    if has_cycle:
        query_tokens.append(RULE_TO_QUERY["CIRCULAR_OWNERSHIP"])

    if not query_tokens:
        return []

    index = get_legal_index()
    combined_query = " ".join(query_tokens)
    return index.search(combined_query, top_k=top_k)


def search_legal_corpus(query: str, top_k: int = 3) -> list[dict]:
    """Direct legal RAG search for user questions."""
    return get_legal_index().search(query, top_k=top_k)
