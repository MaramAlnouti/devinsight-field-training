"""Application setup and JSON API."""
import os
import secrets
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.sessions import SessionMiddleware

from backend import services
from backend.ai import similar_issues
from backend.database import Base, SessionLocal, engine
from backend.models import Issue
from backend.security import editable_fields, require_user
from backend.web import router

Base.metadata.create_all(engine)
app = FastAPI(title="DevInsight AI Lite")

# The secret comes from the environment. A random one is used for local runs.
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    same_site="lax",
    https_only=os.getenv("HTTPS_ONLY") == "1",
    max_age=8 * 60 * 60,
)


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class NewIssue(InputModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)


class UpdateIssue(InputModel):
    title: str = Field(default=None, min_length=1, max_length=200)
    description: str = Field(default=None, max_length=2000)
    priority: Literal["low", "medium", "high"] = None
    status: Literal["open", "in_progress", "closed"] = None


def find_issue(db, issue_id):
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(404, "Issue not found")
    return issue


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/issues", status_code=201)
def add_issue(data: NewIssue, user=Depends(require_user)):
    with SessionLocal() as db:
        issue = services.create_issue(db, user, data.title, data.description)
        return {"message": "saved", "id": issue.id, "category": issue.category}


@app.get("/issues")
def show_issues(user=Depends(require_user)):
    with SessionLocal() as db:
        return db.query(Issue).all()


@app.get("/issues/{issue_id}")
def show_one(issue_id: int, user=Depends(require_user)):
    with SessionLocal() as db:
        return find_issue(db, issue_id)


@app.get("/issues/{issue_id}/similar")
def show_similar(issue_id: int, user=Depends(require_user)):
    with SessionLocal() as db:
        issue = find_issue(db, issue_id)
        return [
            {"id": other.id, "title": other.title, "score": score}
            for other, score in similar_issues(issue, db.query(Issue).all())
        ]


@app.patch("/issues/{issue_id}")
def update_issue(issue_id: int, data: UpdateIssue, user=Depends(require_user)):
    with SessionLocal() as db:
        issue = find_issue(db, issue_id)
        changes = data.model_dump(exclude_unset=True)
        if not set(changes) <= editable_fields(user, issue):
            raise HTTPException(403, "Your role cannot change these fields")
        for field, value in changes.items():
            setattr(issue, field, value)
        db.commit()
        return {"message": "updated"}


@app.delete("/issues/{issue_id}")
def delete_issue(issue_id: int, user=Depends(require_user)):
    if user.role != "reviewer":
        raise HTTPException(403, "Only a reviewer can delete issues")
    with SessionLocal() as db:
        services.delete_issue(db, find_issue(db, issue_id))
    return {"message": "deleted"}


app.include_router(router)
