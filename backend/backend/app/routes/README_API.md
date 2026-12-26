# Week 03 — Backend & Database Run Guide

## Setup & Run (SQLite)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open Swagger UI at `http://127.0.0.1:8000/docs`.

## Sample Requests & Verification Results
1. Create user: `POST /users` -> `{"name":"Michail","email":"michail@example.com","role":"reporter"}`
2. Create category: `POST /categories` -> `{"name":"Backend"}`
3. Create issue: `POST /issues` -> `{"title":"API returns 500","priority":"High","reporter_id":1,"category_id":1}`
4. List/filter issues: `GET /issues?status=Open&priority=High`
5. Resolve issue: `PATCH /issues/1` -> `{"status":"Resolved","resolution_note":"Fixed null check"}`
6. Invalid transition check: `PATCH /issues/1` -> `{"status":"Open"}` (or invalid ID `GET /issues/999` -> `404`)
7. Delete issue: `DELETE /issues/1` -> `204`
