# Week 02 — Requirements and Design (Issue-Tracking System)

## 1. Software Requirements Specification (SRS)

### 1.1 Users & Roles
- **Reporter:** Submits issues, attaches context, and tracks status.
- **Triager / Reviewer:** Validates reports, deduplicates, sets priority, and assigns owners.
- **Assignee / Developer:** Updates progress, documents root cause/fixes, and requests closure.
- **Admin:** Manages roles, categories, workflow rules, and audit retention.

### 1.2 End-to-End Workflow (Including Unsuccessful Paths)
1. **Submit:** Reporter creates an issue with title, description, and category.
   - *Failure path:* Missing required fields or oversized attachment -> rejected with clear validation errors; no record created.
2. **Triage:** Reviewer marks `Triaged` (or `Duplicate` / `Rejected`) and assigns an owner.
   - *Failure path:* Assigning to an inactive/non-existent user or closed issue -> rejected and logged.
3. **In Progress:** Assignee moves issue to `In Progress`.
4. **Resolve & Close:** Assignee adds a resolution note -> `Resolved` -> verified and `Closed`.

### 1.3 Functional Requirements (FR)
| ID | Requirement | Testable Behavior |
| :--- | :--- | :--- |
| FR-01 | Create Issue | Creates an issue with a unique ID and `Open` status when required fields are valid. |
| FR-02 | Input Validation | Rejects invalid/missing payloads with field-level error messages. |
| FR-03 | Triage & Assignment | Updates priority and `assignee_id` only for active eligible users. |
| FR-04 | Lifecycle Transitions | Enforces allowed status transitions; rejects invalid jumps. |
| FR-05 | Comments & Audit Log | Persists comments and immutable status/assignment change history. |
| FR-06 | Search & Filter | Filters issues by status, priority, category, assignee, or keyword. |

### 1.4 Non-Functional Requirements (NFR)
| ID | Category | Measurable Condition |
| :--- | :--- | :--- |
| NFR-01 | Performance | Read/filter API p95 latency <= 500 ms at 100 concurrent users. |
| NFR-02 | Reliability | Transactional writes ensure 0 partial issue records on failure. |
| NFR-03 | Security | Authenticated requests + RBAC; unauthorized actions return HTTP 403. |
| NFR-04 | Auditability | 100% of state changes record actor, timestamp, old value, and new value. |
| NFR-05 | Usability | Validation feedback renders in UI within <= 200 ms of submit. |

---

## 2. User Stories, Acceptance Criteria & Backlog

1. **US-01 (P1 - Must):** As a **Reporter**, I want to submit an issue so the team can investigate it.
   - *Acceptance Criteria:* Valid submit creates `Open` issue and returns its ID; missing title returns 400/validation error without DB insert.
2. **US-02 (P1 - Must):** As a **Triager**, I want to prioritize and assign an issue so ownership is clear.
   - *Acceptance Criteria:* Priority and assignee update persist and appear in audit history; inactive assignee is rejected.
3. **US-03 (P1 - Must):** As an **Assignee**, I want to move an issue to `In Progress` and `Resolved` so progress is tracked.
   - *Acceptance Criteria:* `Open` -> `Closed` without resolution is rejected; `Resolved` requires a non-empty resolution note.
4. **US-04 (P2 - Should):** As a **Reviewer**, I want to filter issues by status and priority so I can focus on urgent items.
   - *Acceptance Criteria:* Combined filters return only matching records with accurate total count.
5. **US-05 (P3 - Could):** As a **Reporter**, I want to attach screenshots and receive status updates so I know when it is fixed.
   - *Acceptance Criteria:* Allowed mime types within size limit attach to issue; disallowed types are rejected.

---

## 3. Diagrams (Mermaid)


### 3.1 Use-Case View
```mermaid
flowchart LR
    Rep[Reporter] --> UC1((Submit Issue))
    Rep --> UC2((View Own Issues))
    Tri[Triager] --> UC3((Triage & Prioritize))
    Tri --> UC4((Assign Issue))
    Dev[Assignee] --> UC5((Update Status))
    Dev --> UC6((Add Resolution Note))
    Adm[Admin] --> UC7((Manage Roles & Categories))
    UC3 -.->|includes| UC8((Search & Filter))
    ```
    ### 3.2 System Architecture
    ```mermaid
    flowchart TB
    subgraph Client[Browser / Client]
        UI[Issue UI & Client Validation]
    end
    subgraph Backend[Backend API & Domain]
        Auth[Auth & RBAC]
        WF[Workflow & Validation Service]
        Audit[Audit Service]
    end
    subgraph Storage[Data Layer]
        DB[(Relational DB)]
        Files[(Attachment Store)]
    end
    UI -->|HTTPS / JSON| Auth
    Auth --> WF
    WF --> Audit
    WF --> DB
    UI -.->|Upload| Files
erDiagram
    USERS ||--o{ ISSUES : reports
    USERS ||--o{ ISSUES : assigned_to
    CATEGORIES ||--o{ ISSUES : classifies
    ISSUES ||--o{ ISSUE_COMMENTS : has
    ISSUES ||--o{ AUDIT_LOGS : tracks
    USERS ||--o{ AUDIT_LOGS : performs

    USERS {
        int id PK
        string name
        string email
        string role
        bool is_active
    }
    CATEGORIES {
        int id PK
        string name
    }
    ISSUES {
        int id PK
        string title
        string status
        string priority
        int reporter_id FK
        int assignee_id FK
        int category_id FK
    }
    ISSUE_COMMENTS {
        int id PK
        int issue_id FK
        int author_id FK
        string body
    }
    AUDIT_LOGS {
        int id PK
        int issue_id FK
        int actor_id FK
        string old_status
        string new_status
        datetime created_at
    }


## 4. Requirement-to-Feature Mapping & GitHub Backlog

| Req ID | Feature / Module | Story | GitHub Issue Title | Priority |
| :--- | :--- | :--- | :--- | :--- |
| FR-01, FR-02 | Issue Intake & Validation | US-01 | `[W2] Create issue API & validation` | P1 |
| FR-03, NFR-03 | Triage & RBAC Guard | US-02 | `[W2] Triage priority & RBAC assignment` | P1 |
| FR-04, FR-05, NFR-02, NFR-04 | State Machine & Audit Log | US-03 | `[W2] Workflow transitions & audit log` | P1 |
| FR-06, NFR-01 | Indexed Search & Filters | US-04 | `[W2] Issue search & filter endpoints` | P2 |

---

## 5. Submission Info
- **Student & GitHub Username:** Michail — `@michailmaayah0-png`
- **Repository:** `michailmaayah0-png/devinsight-ai-lite`
- **Run Instructions:** Docs-only commit for Week 02 requirements and design.
- **Instructor Access:** Collaborator `GhostReaperXX` invited/accepted in `Settings > Collaborators > Add people`.
- **Deadlines Note:** Weekly tasks deadline is `1 January 2027`, while the announcement notes GitHub submission by `28/12/2026`.
