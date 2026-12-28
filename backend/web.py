from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from backend.database import SessionLocal
from backend.models import Issue, User

router = APIRouter()
templates = Jinja2Templates(directory="backend/templates")


@router.get("/ui")
def list_page(request: Request, msg: str = "", q: str = "", status: str = "", sort: str = ""):
    with SessionLocal() as db:
        query = db.query(Issue)
        if q:
            query = query.filter(Issue.title.icontains(q, autoescape=True))
        if status:
            query = query.filter(Issue.status == status)
        issues = query.all()
    if sort == "priority":
        order = {"high": 0, "medium": 1, "low": 2}
        issues = sorted(issues, key=lambda i: order[i.priority])
    data = {"issues": issues, "msg": msg, "q": q, "status": status, "sort": sort}
    return templates.TemplateResponse(request, "list.html", data)


def show_form(request: Request, error: str = ""):
    with SessionLocal() as db:
        users = db.query(User).all()
    return templates.TemplateResponse(request, "form.html", {"users": users, "error": error})


@router.get("/ui/new")
def new_page(request: Request):
    return show_form(request)


@router.post("/ui/new")
def create(request: Request, title: str = Form(""), description: str = Form(""), reporter_id: int = Form(...)):
    if not title.strip():
        return show_form(request, "Title is required")
    with SessionLocal() as db:
        if db.get(User, reporter_id) is None:
            return show_form(request, "Reporter does not exist")
        db.add(Issue(title=title.strip(), description=description.strip(), reporter_id=reporter_id))
        db.commit()
    return RedirectResponse("/ui?msg=Issue saved", status_code=303)

def show_edit(request: Request, issue_id: int, error: str = ""):
    with SessionLocal() as db:
        issue = db.get(Issue, issue_id)
    if issue is None:
        return RedirectResponse("/ui?msg=Issue not found", status_code=303)
    return templates.TemplateResponse(request, "edit.html", {"issue": issue, "error": error})


@router.get("/ui/{issue_id}/edit")
def edit_page(request: Request, issue_id: int):
    return show_edit(request, issue_id)


@router.post("/ui/{issue_id}/edit")
def edit(request: Request, issue_id: int, title: str = Form(""), description: str = Form(""),
         priority: str = Form(...), status: str = Form(...)):
    if not title.strip():
        return show_edit(request, issue_id, "Title is required")
    if priority not in ("low", "medium", "high") or status not in ("open", "in_progress", "closed"):
        return show_edit(request, issue_id, "Invalid priority or status")
    with SessionLocal() as db:
        issue = db.get(Issue, issue_id)
        if issue is None:
            return RedirectResponse("/ui?msg=Issue not found", status_code=303)
        issue.title = title.strip()
        issue.description = description.strip()
        issue.priority = priority
        issue.status = status
        db.commit()
    return RedirectResponse("/ui?msg=Issue updated", status_code=303)