import json
import platform
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    precision_recall_fscore_support,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

SEED = 42
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "issues_dataset.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH)
    df["text"] = df["text"].fillna("").astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()

    missing_count = int((df["text"] == "").sum())
    duplicate_texts = int(df["text"].duplicated().sum())
    class_counts = df["category"].value_counts().to_dict()

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED)
    train_idx, test_idx = next(splitter.split(df, df["category"], groups=df["group_id"]))

    train_df = df.iloc[train_idx].copy()
    test_df = df.iloc[test_idx].copy()

    # Verify zero group overlap between train and test
    overlap = set(train_df["group_id"]).intersection(set(test_df["group_id"]))
    assert not overlap, f"Data leakage detected across groups: {overlap}"

    # Baseline: majority class
    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(train_df["text"], train_df["category"])
    base_preds = baseline.predict(test_df["text"])

    # Lightweight TF-IDF + Logistic Regression pipeline
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=1000, random_state=SEED)),
        ]
    )
    model.fit(train_df["text"], train_df["category"])
    preds = model.predict(test_df["text"])

    def compute_metrics(y_true, y_pred):
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_true, y_pred, average="macro", zero_division=0
        )
        return {
            "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
            "macro_precision": round(float(precision), 4),
            "macro_recall": round(float(recall), 4),
            "macro_f1": round(float(f1), 4),
        }

    report_dict = classification_report(
        test_df["category"], preds, output_dict=True, zero_division=0
    )

    errors = []
    for row, pred in zip(test_df.itertuples(), preds):
        if row.category != pred:
            errors.append(
                {
                    "id": int(row.id),
                    "group_id": row.group_id,
                    "text": row.text,
                    "true_category": row.category,
                    "predicted_category": pred,
                }
            )

    metrics = {
        "seed": SEED,
        "versions": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "dataset_summary": {
            "total_rows": int(len(df)),
            "train_rows": int(len(train_df)),
            "test_rows": int(len(test_df)),
            "missing_text_rows": missing_count,
            "duplicate_text_rows": duplicate_texts,
            "class_counts": class_counts,
        },
        "baseline_majority": compute_metrics(test_df["category"], base_preds),
        "tfidf_logreg": compute_metrics(test_df["category"], preds),
        "per_class_report": report_dict,
        "error_count": len(errors),
        "errors": errors,
    }

    joblib.dump(model, ARTIFACTS_DIR / "issue_classifier.joblib")
    (ARTIFACTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("Saved model to:", ARTIFACTS_DIR / "issue_classifier.joblib")
    print("Baseline (majority):", metrics["baseline_majority"])
    print("TF-IDF + LogReg:   ", metrics["tfidf_logreg"])
    print("Errors on test set:", len(errors))


if __name__ == "__main__":
    main()
