from decimal import Decimal
from db.connection import get_connection

# Thresholds and weights used by the rule engine
DIRECTOR_THRESHOLD = 5
ADDRESS_THRESHOLD = 10
CAPITAL_RATIO_THRESHOLD = 10.0

RULE_WEIGHTS = {
    "SHARED_DIRECTOR": 2.0,
    "SHARED_ADDRESS": 1.5,
    "CAPITAL_MISMATCH": 1.0,
    "STRUCK_OFF_STATUS": 1.5,
}


def _to_float(value):
    """Convert Decimal or numeric values to plain Python float."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def get_company_by_cin(cin: str) -> dict | None:
    """Fetch a single company record from PostgreSQL by CIN."""
    clean_cin = (cin or "").strip().upper()
    if not clean_cin:
        return None

    sql = """
    SELECT
        cin, company_name, roc, company_type, company_category,
        company_class, authorized_capital, paid_up_capital,
        registration_date, registered_office_address, listing_status,
        company_status, state, nic_code, industry,
        address_key, address_company_count, capital_ratio,
        building_key, building_company_count
    FROM public.companies
    WHERE UPPER(TRIM(cin)) = %s
    LIMIT 1;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (clean_cin,))
            row = cur.fetchone()
            if row is None:
                return None
            columns = [desc.name for desc in cur.description]
            data = dict(zip(columns, row))

    # Make values JSON-friendly
    for key in ("authorized_capital", "paid_up_capital", "capital_ratio"):
        data[key] = _to_float(data.get(key))
    if data.get("registration_date") is not None:
        data["registration_date"] = str(data["registration_date"])
    return data


def _check_shared_directors(cur, cin: str) -> dict:
    """Check if any director of this company is on > 5 companies."""
    sql = """
    WITH target_dirs AS (
        SELECT DISTINCT din, director_name
        FROM public.company_directors
        WHERE UPPER(TRIM(cin)) = %s AND din IS NOT NULL
    )
    SELECT
        t.din,
        MAX(t.director_name) AS director_name,
        COUNT(DISTINCT UPPER(TRIM(cd.cin))) AS total_companies
    FROM target_dirs t
    JOIN public.company_directors cd ON cd.din = t.din
    GROUP BY t.din
    ORDER BY total_companies DESC;
    """
    cur.execute(sql, (cin,))
    rows = cur.fetchall()

    directors = []
    flagged_directors = []
    for din, name, count in rows:
        item = {"din": din, "name": name, "company_count": count}
        directors.append(item)
        if count > DIRECTOR_THRESHOLD:
            flagged_directors.append(item)

    return {
        "directors": directors,
        "flagged_directors": flagged_directors,
    }


def _check_shared_address(company: dict) -> dict | None:
    """Check if the company shares its normalized address/building with > 10 entities."""
    addr_count = company.get("address_company_count")
    bldg_count = company.get("building_company_count")

    # Use whichever count is available and higher
    counts = [c for c in (addr_count, bldg_count) if c is not None]
    if not counts:
        return None

    max_count = max(counts)
    if max_count > ADDRESS_THRESHOLD:
        return {
            "address_company_count": addr_count,
            "building_company_count": bldg_count,
            "threshold": ADDRESS_THRESHOLD,
            "address_key": company.get("address_key") or company.get("building_key"),
        }
    return None


def _check_capital_mismatch(company: dict) -> dict | None:
    """Check if authorized capital is >= 10x paid-up capital."""
    ratio = company.get("capital_ratio")
    auth = company.get("authorized_capital")
    paid = company.get("paid_up_capital")

    if ratio is None and auth is not None and paid is not None and paid > 0:
        ratio = round(auth / paid, 2)

    if ratio is None:
        return None

    if ratio >= CAPITAL_RATIO_THRESHOLD:
        return {
            "authorized_capital": auth,
            "paid_up_capital": paid,
            "capital_ratio": ratio,
            "threshold": CAPITAL_RATIO_THRESHOLD,
        }
    return None


def evaluate_company(cin: str, include_strike_off: bool = True) -> dict:
    """
    Run deterministic shell-company screening rules for one CIN.

    Set include_strike_off=False during Strike-Off evaluation to avoid
    using the ground-truth label inside the prediction.
    """
    clean_cin = (cin or "").strip().upper()
    company = get_company_by_cin(clean_cin)

    if company is None:
        return {
            "cin": clean_cin,
            "company": None,
            "status": "NOT FOUND",
            "risk_score": 0.0,
            "reasons": [],
            "evidence": {},
            "directors": [],
            "missing_data": ["company_record"],
        }

    reasons = []
    evidence = {}
    missing_data = []
    risk_score = 0.0

    # 1. Shared director check
    with get_connection() as conn:
        with conn.cursor() as cur:
            dir_result = _check_shared_directors(cur, clean_cin)

    if dir_result["flagged_directors"]:
        reasons.append("SHARED_DIRECTOR")
        evidence["SHARED_DIRECTOR"] = dir_result["flagged_directors"]
        risk_score += RULE_WEIGHTS["SHARED_DIRECTOR"]

    # 2. Shared address/building check
    if company.get("address_company_count") is None and company.get("building_company_count") is None:
        missing_data.append("address_count")
    else:
        addr_evidence = _check_shared_address(company)
        if addr_evidence:
            reasons.append("SHARED_ADDRESS")
            evidence["SHARED_ADDRESS"] = addr_evidence
            risk_score += RULE_WEIGHTS["SHARED_ADDRESS"]

    # 3. Capital mismatch check
    if company.get("capital_ratio") is None and (
        company.get("authorized_capital") is None or company.get("paid_up_capital") is None
    ):
        missing_data.append("capital_data")
    else:
        cap_evidence = _check_capital_mismatch(company)
        if cap_evidence:
            reasons.append("CAPITAL_MISMATCH")
            evidence["CAPITAL_MISMATCH"] = cap_evidence
            risk_score += RULE_WEIGHTS["CAPITAL_MISMATCH"]

    # 4. Struck-off status check
    company_status = (company.get("company_status") or "").strip()
    if include_strike_off and "strike" in company_status.lower():
        reasons.append("STRUCK_OFF_STATUS")
        evidence["STRUCK_OFF_STATUS"] = {"company_status": company_status}
        risk_score += RULE_WEIGHTS["STRUCK_OFF_STATUS"]

    # Final screening label
    if reasons:
        status = "FLAGGED"
    elif missing_data:
        status = "INSUFFICIENT DATA"
    else:
        status = "NOT FLAGGED"

    return {
        "cin": clean_cin,
        "company": company,
        "status": status,
        "risk_score": round(risk_score, 2),
        "reasons": reasons,
        "evidence": evidence,
        "directors": dir_result["directors"],
        "missing_data": missing_data,
    }
