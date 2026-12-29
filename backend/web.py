"""Web pages."""
from collections import Counter
from urllib.parse import quote

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError

from backend import services
from backend.ai import similar_issues
from backend.database import SessionLocal
from backend.models import Issue, User
from backend.security import editable_fields, get_user, hash_password, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="backend/templates")


def go(url: str, msg: str = ""):
    if msg:
        url += f"?msg={quote(msg)}"
    return RedirectResponse(url, status_code=303)


def page(request: Request, name: str, data: dict, status_code: int = 200):
    data.setdefault("user", get_user(request))
    return templates.TemplateResponse(request, name, data, status_code=status_code)


@router.get("/")
def home():
    return go("/ui")


@router.get("/ui/login")
def login_page(request: Request):
    return page(request, "login.html", {"error": ""})


@router.post("/ui/login")
def login(request: Request, username: str = Form(""), password: str = Form("")):
    with SessionLocal() as db:
        user = db.query(User).filter_by(username=username.strip()).first()
    if user is None or not verify_password(password, user.password_hash):
        # Same message for both cases, so usernames are not revealed.
        return page(request, "login.html", {"error": "Wrong username or password"}, 401)
    request.session.clear()
    request.session["user_id"] = user.id
    return go("/ui")


@router.get("/ui/register")
def register_page(request: Request):
    return page(request, "register.html", {"error": ""})


@router.post("/ui/register")
def register(request: Request, username: str = Form(""), password: str = Form("")):
    username = username.strip()

    def fail(error):
        return page(request, "register.html", {"error": error}, 400)

    if not (3 <= len(username) <= 30) or not username.isalnum():
        return fail("Username must be 3 to 30 letters or numbers")
    if not (8 <= len(password) <= 128):
        return fail("Password must be 8 to 128 characters")
    with SessionLocal() as db:
        if db.query(User).filter_by(username=username).first():
            return fail("Username is already taken")
        # The role is fixed here, so nobody can sign up as a reviewer or developer.
        user = User(username=username, password_hash=hash_password(password), role="reporter")
        db.add(user)
        try:
            db.commit()
        except IntegrityError:
            return fail("Username is already taken")
        request.session.clear()
        request.session["user_id"] = user.id
    return go("/ui")


@router.post("/ui/logout")
def logout(request: Request):
    request.session.clear()
    return go("/ui/login")


@router.get("/ui")
def list_page(request: Request, msg: str = "", q: str = "", status: str = "", sort: str = ""):
    if get_user(request) is None:
        return go("/ui/login")
    with SessionLocal() as db:
        query = db.query(Issue)
        if q:
            query = query.filter(Issue.title.icontains(q, autoescape=True))
        if status:
            query = query.filter(Issue.status == status)
        issues = query.order_by(Issue.id).all()
        everything = db.query(Issue.priority, Issue.status).all()
    if sort == "priority":
        order = {"high": 0, "medium": 1, "low": 2}
        issues = sorted(issues, key=lambda i: order[i.priority])
    data = {"issues": issues, "msg": msg, "q": q, "status": status, "sort": sort,
            "by_priority": Counter(row.priority for row in everything),
            "by_status": Counter(row.status for row in everything)}
    return page(request, "list.html", data)


@router.get("/ui/new")
def new_page(request: Request):
    if get_user(request) is None:
        return go("/ui/login")
    return page(request, "form.html", {"error": ""})


@router.post("/ui/new")
def create(request: Request, title: str = Form(""), description: str = Form("")):
    user = get_user(request)
    if user is None:
        return go("/ui/login")
    title, description = title.strip(), description.strip()
    if not title:
        return page(request, "form.html", {"error": "Title is required"})
    if len(title) > 200 or len(description) > 2000:
        return page(request, "form.html", {"error": "Text is too long"})
    with SessionLocal() as db:
        issue = services.create_issue(db, user, title, description)
        issue_id, category = issue.id, issue.category
    return go(f"/ui/{issue_id}/edit", f"Issue saved. Predicted category: {category}")


def show_edit(request: Request, user, issue_id: int, error: str = "", msg: str = ""):
    with SessionLocal() as db:
        issue = db.get(Issue, issue_id)
        if issue is None:
            return go("/ui", "Issue not found")
        similar = similar_issues(issue, db.query(Issue).all())
    data = {"issue": issue, "error": error, "msg": msg, "similar": similar,
            "user": user, "can": editable_fields(user, issue)}
    return page(request, "edit.html", data)


@router.get("/ui/{issue_id}/edit")
def edit_page(request: Request, issue_id: int, msg: str = ""):
    user = get_user(request)
    if user is None:
        return go("/ui/login")
    return show_edit(request, user, issue_id, msg=msg)


@router.post("/ui/{issue_id}/edit")
def edit(request: Request, issue_id: int, title: str = Form(None), description: str = Form(None),
         priority: str = Form(None), status: str = Form(None)):
    user = get_user(request)
    if user is None:
        return go("/ui/login")
    sent = {"title": title, "description": description, "priority": priority, "status": status}
    changes = {k: v.strip() for k, v in sent.items() if v is not None}
    with SessionLocal() as db:
        issue = db.get(Issue, issue_id)
        if issue is None:
            return go("/ui", "Issue not found")
        allowed = editable_fields(user, issue)
        if not allowed or not set(changes) <= allowed:
            return go("/ui", "Access denied")
        # A disabled or empty textarea may be missing, so only sent fields change.
        if changes.get("title") == "":
            return show_edit(request, user, issue_id, "Title is required")
        if len(changes.get("title", "")) > 200 or len(changes.get("description", "")) > 2000:
            return show_edit(request, user, issue_id, "Text is too long")
        if (changes.get("priority", "low") not in ("low", "medium", "high")
                or changes.get("status", "open") not in ("open", "in_progress", "closed")):
            return show_edit(request, user, issue_id, "Invalid priority or status")
        for field, value in changes.items():
            setattr(issue, field, value)
        db.commit()
    return go("/ui", "Issue updated")


@router.post("/ui/{issue_id}/duplicate")
def mark_duplicate(request: Request, issue_id: int, original_id: int = Form(...)):
    user = get_user(request)
    if user is None:
        return go("/ui/login")
    if user.role != "reviewer":
        return go("/ui", "Access denied")
    with SessionLocal() as db:
        issue, original = db.get(Issue, issue_id), db.get(Issue, original_id)
        if issue is None or original is None or issue_id == original_id:
            return go("/ui", "Invalid original issue")
        issue.duplicate_of = original_id
        issue.status = "closed"
        issue.close_reason = f"Duplicate of issue #{original_id}"
        db.commit()
    return go("/ui", "Closed as duplicate")


@router.post("/ui/{issue_id}/delete")
def delete(request: Request, issue_id: int):
    user = get_user(request)
    if user is None:
        return go("/ui/login")
    if user.role != "reviewer":
        return go("/ui", "Access denied")
    with SessionLocal() as db:
        issue = db.get(Issue, issue_id)
        if issue is None:
            return go("/ui", "Issue not found")
        services.delete_issue(db, issue)
    return go("/ui", "Issue deleted")
