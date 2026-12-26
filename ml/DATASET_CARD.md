# Dataset Card — Issue Category Classification

- **Source & License:** Synthetic/fictional issue reports created for Week 05 training (permitted for local academic use; no PII).
- **Categories:** `Backend`, `Frontend`, `Database`, `Security`, `DevOps`.
- **Labeling Rules:**
  - `Backend`: API routes, status transitions, pagination, server-side request handling.
  - `Frontend`: HTML/Jinja2 templates, CSS/Bootstrap layout, browser forms, client interactions.
  - `Database`: schemas, indexes, foreign keys, migrations, SQLite/relational storage.
  - `Security`: auth, tokens, CORS, input sanitization, access control.
  - `DevOps`: builds, CI/CD workflows, containers, runtime env config.
- **Leakage Prevention:** `GroupShuffleSplit` groups near-identical/related reports (`group_id`) so they never split across train and test.
