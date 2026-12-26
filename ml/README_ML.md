# Week 05 — Applied Machine Learning (Issue Classifier)

## Reproduce Locally
```bash
cd ml
python -m venv .venv
# Windows CMD/PowerShell:
.venv\Scripts\activate
pip install -r requirements.txt
python train.py
```

## Outputs
- `artifacts/issue_classifier.joblib`: fitted TF-IDF + Logistic Regression pipeline.
- `artifacts/metrics.json`: dataset checks, baseline vs model metrics, per-class report, and error analysis.
