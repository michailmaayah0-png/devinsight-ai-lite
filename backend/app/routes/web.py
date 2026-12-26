from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AuditLog, Category, Issue, User

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter(tags=["Web UI"])


@router.get("/", response_class=HTMLResponse)
def issues_page(
    request: Request,
    q: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Issue)
    if q:
        query = query.filter(Issue.title.ilike(f"%{q}%"))
    if status:
        query = query.filter(Issue.status == status)
    if priority:
        query = query.filter(Issue.priority == priority)
    issues = query.order_by(Issue.id.desc()).all()
    return templates.TemplateResponse(
        request,
        "issues_list.html",
        {"title": "Issues", "issues": issues, "q": q, "status": status, "priority": priority},
    )


@router.get("/ui/issues/new", response_class=HTMLResponse)
def new_issue_page(request: Request):
    return templates.TemplateResponse(request, "issue_form.html", {"title": "Create Issue", "issue": None})


@router.post("/ui/issues/new")
def create_issue_form(
    request: Request,
    title: str = Form(...),
    description: Optional[str] = Form(None),
    priority: str = Form("Medium"),
    reporter_id: int = Form(...),
    category_id: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    reporter = db.query(User).filter(User.id == reporter_id, User.is_active.is_(True)).first()
    if not reporter:
        return templates.TemplateResponse(
            request, "issue_form.html", {"title": "Create Issue", "issue": None, "error": "Invalid or inactive reporter ID."}
        )
    cat_id = int(category_id) if category_id and category_id.strip() else None
    if cat_id is not None and not db.query(Category).filter(Category.id == cat_id).first():
        return templates.TemplateResponse(
            request, "issue_form.html", {"title": "Create Issue", "issue": None, "error": "Category ID not found."}
        )
    issue = Issue(title=title.strip(), description=description, priority=priority, status="Open", reporter_id=reporter_id, category_id=cat_id)
    db.add(issue)
    db.flush()
    db.add(AuditLog(issue_id=issue.id, actor_id=reporter_id, old_status=None, new_status="Open"))
    db.commit()
    db.refresh(issue)
    return RedirectResponse(url=f"/ui/issues/{issue.id}", status_code=303)


@router.get("/ui/issues/{issue_id}", response_class=HTMLResponse)
def issue_detail_page(request: Request, issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return HTMLResponse("<h1>Issue not found</h1>", status_code=404)
    return templates.TemplateResponse(request, "issue_detail.html", {"title": f"Issue #{issue.id}", "issue": issue})


@router.get("/ui/issues/{issue_id}/edit", response_class=HTMLResponse)
def edit_issue_page(request: Request, issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return HTMLResponse("<h1>Issue not found</h1>", status_code=404)
    return templates.TemplateResponse(request, "issue_form.html", {"title": f"Edit Issue #{issue.id}", "issue": issue})


@router.post("/ui/issues/{issue_id}/edit")
def edit_issue_form(
    request: Request,
    issue_id: int,
    title: str = Form(...),
    description: Optional[str] = Form(None),
    priority: str = Form("Medium"),
    db: Session = Depends(get_db),
):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return HTMLResponse("<h1>Issue not found</h1>", status_code=404)
    issue.title = title.strip()
    issue.description = description
    issue.priority = priority
    db.commit()
    return RedirectResponse(url=f"/ui/issues/{issue.id}", status_code=303)
