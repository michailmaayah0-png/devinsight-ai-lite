from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, Category, Issue, IssueComment, User
from app.schemas import (
    CategoryCreate,
    CategoryOut,
    IssueCreate,
    IssueOut,
    IssueUpdate,
    UserCreate,
    UserOut,
)

router = APIRouter(tags=["Issues"])

ALLOWED_TRANSITIONS = {
    "Open": {"Triaged", "In Progress", "Rejected", "Duplicate"},
    "Triaged": {"In Progress", "Resolved", "Rejected", "Duplicate"},
    "In Progress": {"Resolved", "Triaged"},
    "Resolved": {"Closed", "In Progress"},
    "Closed": set(),
    "Rejected": {"Open"},
    "Duplicate": {"Open"},
}


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(**payload.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(Category).filter(Category.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Category already exists")
    cat = Category(**payload.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.post("/issues", response_model=IssueOut, status_code=status.HTTP_201_CREATED)
def create_issue(payload: IssueCreate, db: Session = Depends(get_db)):
    reporter = db.query(User).filter(User.id == payload.reporter_id, User.is_active.is_(True)).first()
    if not reporter:
        raise HTTPException(status_code=400, detail="Valid active reporter_id is required")

    if payload.assignee_id is not None:
        assignee = db.query(User).filter(User.id == payload.assignee_id, User.is_active.is_(True)).first()
        if not assignee:
            raise HTTPException(status_code=400, detail="Assignee must be an active user")

    if payload.category_id is not None:
        category = db.query(Category).filter(Category.id == payload.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")

    try:
        issue = Issue(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            status="Open",
            reporter_id=payload.reporter_id,
            assignee_id=payload.assignee_id,
            category_id=payload.category_id,
        )
        db.add(issue)
        db.flush()

        log = AuditLog(
            issue_id=issue.id,
            actor_id=payload.reporter_id,
            old_status=None,
            new_status="Open",
        )
        db.add(log)
        db.commit()
        db.refresh(issue)
        return issue
    except Exception:
        db.rollback()
        raise


@router.get("/issues", response_model=List[IssueOut])
def list_issues(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    priority: Optional[str] = None,
    category_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Issue)
    if status_filter:
        query = query.filter(Issue.status == status_filter)
    if priority:
        query = query.filter(Issue.priority == priority)
    if category_id is not None:
        query = query.filter(Issue.category_id == category_id)
    if assignee_id is not None:
        query = query.filter(Issue.assignee_id == assignee_id)
    if q:
        query = query.filter(Issue.title.ilike(f"%{q}%"))
    return query.order_by(Issue.id.desc()).all()


@router.get("/issues/{issue_id}", response_model=IssueOut)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@router.patch("/issues/{issue_id}", response_model=IssueOut)
def update_issue(issue_id: int, payload: IssueUpdate, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if payload.assignee_id is not None:
        assignee = db.query(User).filter(User.id == payload.assignee_id, User.is_active.is_(True)).first()
        if not assignee:
            raise HTTPException(status_code=400, detail="Assignee must be an active user")
        issue.assignee_id = payload.assignee_id

    if payload.category_id is not None:
        category = db.query(Category).filter(Category.id == payload.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
        issue.category_id = payload.category_id

    if payload.title is not None:
        issue.title = payload.title
    if payload.description is not None:
        issue.description = payload.description
    if payload.priority is not None:
        issue.priority = payload.priority

    if payload.status is not None and payload.status != issue.status:
        allowed = ALLOWED_TRANSITIONS.get(issue.status, set())
        if payload.status not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status transition from '{issue.status}' to '{payload.status}'",
            )
        if payload.status == "Resolved" and not (payload.resolution_note and payload.resolution_note.strip()):
            raise HTTPException(status_code=400, detail="resolution_note is required when resolving an issue")

        old_status = issue.status
        issue.status = payload.status

        if payload.resolution_note and payload.resolution_note.strip():
            actor = issue.assignee_id or issue.reporter_id
            db.add(IssueComment(issue_id=issue.id, author_id=actor, body=payload.resolution_note.strip()))

        db.add(
            AuditLog(
                issue_id=issue.id,
                actor_id=issue.assignee_id or issue.reporter_id,
                old_status=old_status,
                new_status=payload.status,
            )
        )

    db.commit()
    db.refresh(issue)
    return issue


@router.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    db.delete(issue)
    db.commit()
    return None
