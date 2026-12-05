import numpy as np
from sklearn.ensemble import RandomForestClassifier
from db.connection import get_connection


def load_ml_dataset() -> tuple[list[str], np.ndarray, np.ndarray]:
    """
    Build a feature matrix X and binary Strike-Off labels y for all
    companies in PostgreSQL.

    Features per company:
      [max_director_companies, director_count, address_count, capital_ratio, ownership_links]
    """
    sql = """
    WITH dir_totals AS (
        SELECT din, COUNT(DISTINCT UPPER(TRIM(cin))) AS total_cos
        FROM public.company_directors
        WHERE din IS NOT NULL AND cin IS NOT NULL
        GROUP BY din
    ),
    comp_dir_stats AS (
        SELECT
            UPPER(TRIM(cd.cin)) AS cin,
            COUNT(DISTINCT cd.din) AS dir_count,
            COALESCE(MAX(dt.total_cos), 0) AS max_dir_cos
        FROM public.company_directors cd
        LEFT JOIN dir_totals dt ON dt.din = cd.din
        WHERE cd.cin IS NOT NULL
        GROUP BY UPPER(TRIM(cd.cin))
    ),
    own_stats AS (
        SELECT cin, COUNT(*) AS own_links
        FROM (
            SELECT UPPER(TRIM(parent_cin)) AS cin FROM public.company_ownership
            UNION ALL
            SELECT UPPER(TRIM(child_cin)) AS cin FROM public.company_ownership
        ) t
        GROUP BY cin
    )
    SELECT
        UPPER(TRIM(c.cin)) AS cin,
        COALESCE(cds.max_dir_cos, 0) AS max_dir_cos,
        COALESCE(cds.dir_count, 0) AS dir_count,
        COALESCE(c.address_company_count, c.building_company_count, 1) AS addr_count,
        COALESCE(
            c.capital_ratio,
            CASE WHEN c.paid_up_capital > 0 THEN c.authorized_capital / c.paid_up_capital ELSE 1.0 END,
            1.0
        ) AS cap_ratio,
        COALESCE(os.own_links, 0) AS own_links,
        CASE WHEN LOWER(COALESCE(c.company_status, '')) LIKE '%strike%' THEN 1 ELSE 0 END AS is_struck_off
    FROM public.companies c
    LEFT JOIN comp_dir_stats cds ON cds.cin = UPPER(TRIM(c.cin))
    LEFT JOIN own_stats os ON os.cin = UPPER(TRIM(c.cin))
    ORDER BY cin;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()

    cins = []
    features = []
    labels = []
    for cin, max_d, d_cnt, addr_cnt, cap_ratio, own_links, label in rows:
        cins.append(cin)
        features.append([
            float(max_d),
            float(d_cnt),
            float(addr_cnt),
            float(cap_ratio),
            float(own_links),
        ])
        labels.append(int(label))

    return cins, np.array(features, dtype=float), np.array(labels, dtype=int)


_MODEL_CACHE: dict | None = None


def _get_trained_model():
    """Train and cache a RandomForestClassifier on the PostgreSQL dataset."""
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    cins, X, y = load_ml_dataset()
    clf = RandomForestClassifier(n_estimators=50, max_depth=4, random_state=42)
    clf.fit(X, y)

    _MODEL_CACHE = {
        "model": clf,
        "feature_map": {cin: X[i] for i, cin in enumerate(cins)},
    }
    return _MODEL_CACHE


def predict_ml_risk(cin: str) -> dict:
    """Return ML Risk Probability (0-100%) and extracted features for a CIN."""
    clean_cin = (cin or "").strip().upper()
    cache = _get_trained_model()
    vec = cache["feature_map"].get(clean_cin)

    if vec is None:
        return {
            "ml_probability": 0.0,
            "ml_predicted_flag": False,
            "model_name": "RandomForestClassifier",
            "features": {},
        }

    prob = float(cache["model"].predict_proba(vec.reshape(1, -1))[0][1]) * 100.0
    return {
        "ml_probability": round(prob, 1),
        "ml_predicted_flag": prob >= 50.0,
        "model_name": "RandomForestClassifier",
        "features": {
            "max_director_companies": int(vec[0]),
            "director_count": int(vec[1]),
            "address_cluster_size": int(vec[2]),
            "capital_ratio": round(float(vec[3]), 2),
            "ownership_links": int(vec[4]),
        },
    }
