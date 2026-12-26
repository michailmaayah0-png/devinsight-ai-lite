# DevInsight AI Lite — Week 01: Python Issue-Processing Utility

## Overview
A lightweight Python utility for reading, validating, searching, sorting, and summarizing software issue records.

## Student & Submission Info
- **Student Name:** michailmaayah
- **GitHub Username:** michailmaayah0
- **Week 01 Work Link:** [https://github.com/michailmaayah0-png/devinsight-ai-lite]


## Setup & Run Instructions

### 1. Create and activate a virtual environment
**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Run the utility
```bash
python -m src.main
```

## Big-O Complexity Explanation: `validate_records(raw_records)`
- **Time Complexity:** $O(n)$, where $n$ is the number of input records. Each record is visited once, and checking/inserting `issue_id` into a Python `set` (`seen_ids`) takes $O(1)$ average time.
- **Space Complexity:** $O(n)$ in the worst case to store up to $n$ validated `Issue` objects, $n$ IDs in `seen_ids`, and error entries for invalid records.
- ## Week 03 — Backend & Database
- **Student & GitHub:** Michail — `@michailmaayah0-png`
- **Guide & Endpoints:** [backend/README_API.md](backend/README_API.md)
- **Run Command:** `cd backend && uvicorn app.main:app --reload` (after installing `requirements.txt`)

## Boundary Cases Tested
- **Empty list (`[]`):** Returns empty valid/error lists and zero counts without crashing.
- **Missing or empty title:** Rejected by `Issue.from_dict()` with a clear `ValidationError`.
- **Duplicate ID:** Detected in $O(1)$ average time via `seen_ids` (`set`) and recorded in rejected items.
- **Invalid priority:** Rejected when outside `{"low", "medium", "high", "critical"}`.
## Week 04 — Full-Stack Web Application
- **Student & GitHub:** Michail — `@michailmaayah0-png`
- **Web UI URL (local):** `http://127.0.0.1:8000/`
- **Run Command:** `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
- **Screenshots:** `docs/week-04-screenshots/`
## Week 05 — Applied Machine Learning
- **Student & GitHub:** Michail — `@michailmaayah0-png`
- **Dataset & Card:** [ml/data/issues_dataset.csv](ml/data/issues_dataset.csv) | [ml/DATASET_CARD.md](ml/DATASET_CARD.md)
- **Training & Guide:** [ml/train.py](ml/train.py) | [ml/README_ML.md](ml/README_ML.md)
- **Run Command:** `cd ml && pip install -r requirements.txt && python train.py`
- ## Week 08 — Final Capstone Delivery
- **Final Report:** [docs/FINAL_CAPSTONE.md](docs/FINAL_CAPSTONE.md)
- **Quick Setup (Backend + Tests):** `cd backend && pip install -r requirements.txt && pytest -v`
- **Quick Run (Local):** `cd backend && uvicorn app.main:app --reload`
- **Quick Train (ML):** `cd ml && pip install -r requirements.txt && python train.py`
## Week 07 — Testing and Free Deployment
- **Student & GitHub:** Michail — `@michailmaayah0-png`
- **Live HTTPS URL:** `https://YOUR-RENDER-APP.onrender.com/`
- **Run Tests Locally:** `cd backend && pytest -v`
- **Notes:** Cold-start delay occurs on Render Free sleep; persistent storage uses Neon Free PostgreSQL.
