from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from db.connection import get_connection
from agents.rule_engine import evaluate_company
from agents.ml_scorer import load_ml_dataset


def _compute_metrics(y_true: list[int], y_pred: list[int]) -> dict:
    tp = fp = fn = tn = 0
    for yt, yp in zip(y_true, y_pred):
        if yp == 1 and yt == 1:
            tp += 1
        elif yp == 1 and yt == 0:
            fp += 1
        elif yp == 0 and yt == 1:
            fn += 1
        else:
            tn += 1

    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
    f1 = round(2 * precision * recall / (precision + recall), 4) if (precision + recall) > 0 else 0.0

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
    }


def evaluate_dataset() -> dict:
    """
    Evaluate Rule-Only, ML-Only (5-Fold CV), and Hybrid (Rules + ML)
    against actual Strike-Off companies in PostgreSQL.
    """
    cins, X, y_array = load_ml_dataset()
    y_true = [int(v) for v in y_array]

    # 1. Rule-Only predictions (excluding Strike-Off status itself)
    rule_preds = []
    for cin in cins:
        result = evaluate_company(cin, include_strike_off=False)
        rule_preds.append(1 if result["status"] == "FLAGGED" else 0)

    # 2. ML-Only predictions via 5-Fold Stratified Cross-Validation (no data leakage)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    clf = RandomForestClassifier(n_estimators=50, max_depth=4, random_state=42)
    ml_probs = cross_val_predict(clf, X, y_array, cv=cv, method="predict_proba")[:, 1]
    ml_preds = [1 if p >= 0.5 else 0 for p in ml_probs]

    # 3. Hybrid (Rule-Only AND high-confidence ML / OR combined)
    hybrid_preds = [
        1 if (rp == 1 and mp >= 0.35) or (mp >= 0.65) else 0
        for rp, mp in zip(rule_preds, ml_probs)
    ]

    rule_metrics = _compute_metrics(y_true, rule_preds)
    ml_metrics = _compute_metrics(y_true, ml_preds)
    hybrid_metrics = _compute_metrics(y_true, hybrid_preds)

    return {
        "total_companies": len(cins),
        **rule_metrics,
        "ablation_study": [
            {"model": "Rule-Only (Structural)", **rule_metrics},
            {"model": "ML-Only (RandomForest 5-Fold CV)", **ml_metrics},
            {"model": "Hybrid (Rules + ML Verification)", **hybrid_metrics},
        ],
        "note": "Evaluated using 5-fold cross-validation for ML to prevent train-test leakage.",
    }
