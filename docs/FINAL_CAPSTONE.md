# Final Capstone Delivery — DevInsight AI Lite

- **Student & GitHub:** Michail — `@michailmaayah0-png`
- **Instructor Collaborator:** `GhostReaperXX`
- **Deadline:** 1 January 2027
- **Release Tag / Final Commit:** `v1.0.0-capstone` (update with actual tag/SHA)
- **Live HTTPS URL:** `https://YOUR-RENDER-APP.onrender.com/`

## 1. Requirements Traceability Matrix
| Requirement | Status | Evidence / Location |
|---|---|---|
| Requirements, Architecture & ERD | Completed | `docs/week-02-requirements-and-design.md` |
| Backend CRUD & SQLite Persistence | Completed | `backend/app/` |
| Full-Stack UI (Jinja2 + Bootstrap) | Completed | `backend/app/templates/`, `backend/app/static/app.js` |
| Issue Category Classifier (TF-IDF + LogReg) | Completed | `ml/train.py`, `ml/artifacts/metrics.json` |
| Duplicate Suggestions | Documented / Partial | Note exact implementation or limitation |
| Automated Tests & GitHub Actions | Completed | `backend/tests/test_issues_api.py`, `.github/workflows/tests.yml` |
| Free Deployment (Render + Neon) | Completed | `render.yaml`, live HTTPS URL |

## 2. Known Limitations & Future Improvements
- **Cold Start:** Render Free spins down after inactivity; first request may take extra seconds.
- **Scope / Edge Cases:** List any unverified features or UI/ML edge cases honestly.
- **Future Work:** Add richer duplicate-detection embeddings, role-based auth, and expanded test coverage.

## 3. Demo Runbook (2–3 Minutes)
1. Open live URL (`/`) and verify `/health`.
2. Create an issue via form, edit it, and filter/search.
3. Trigger an invalid status transition to show error handling, then apply a valid transition.
4. Show ML evaluation summary (`ml/artifacts/metrics.json`) and passing GitHub Actions run.
5. Point to commit history for individual contribution evidence.
