from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.database import Base, SessionLocal, engine
from backend.models import Issue, User
from backend.web import router

Base.metadata.create_all(engine)
app = FastAPI(title="DevInsight AI Lite")


class NewUser(BaseModel):
    username: str = Field(min_length=1)
    role: Literal["reporter", "reviewer", "developer"]


class NewIssue(BaseModel):
    model_config = {"str_strip_whitespace": True}

    title: str = Field(min_length=1)
    description: str = ""
    reporter_id: int


class UpdateIssue(BaseModel):
    model_config = {"str_strip_whitespace": True}

    title: str = Field(default=None, min_length=1)
    priority: Literal["low", "medium", "high"] = None
    status: Literal["open", "in_progress", "closed"] = None
    duplicate_of: int | None = None
    close_reason: str | None = None


def find_issue(db, issue_id):
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(404, "Issue not found")
    return issue


@app.post("/users")
def add_user(data: NewUser):
    with SessionLocal() as db:
        if db.query(User).filter_by(username=data.username).first():
            raise HTTPException(409, "Username already exists")
        user = User(username=data.username, role=data.role)
        db.add(user)
        db.commit()
        return {"message": "saved", "id": user.id}


@app.post("/issues")
def add_issue(data: NewIssue):
    with SessionLocal() as db:
        if db.get(User, data.reporter_id) is None:
            raise HTTPException(400, "Reporter does not exist")
        issue = Issue(title=data.title, description=data.description, reporter_id=data.reporter_id)
        db.add(issue)
        db.commit()
        return {"message": "saved", "id": issue.id}


@app.get("/issues")
def show_issues():
    with SessionLocal() as db:
        return db.query(Issue).all()


@app.get("/issues/{issue_id}")
def show_one(issue_id: int):
    with SessionLocal() as db:
        return find_issue(db, issue_id)


@app.patch("/issues/{issue_id}")
def update_issue(issue_id: int, data: UpdateIssue):
    with SessionLocal() as db:
        issue = find_issue(db, issue_id)
        if data.duplicate_of is not None:
            if data.duplicate_of == issue_id or db.get(Issue, data.duplicate_of) is None:
                raise HTTPException(400, "Invalid original issue")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(issue, field, value)
        db.commit()
        return {"message": "updated"}


@app.delete("/issues/{issue_id}")
def delete_issue(issue_id: int):
    with SessionLocal() as db:
        issue = find_issue(db, issue_id)
        db.query(Issue).filter_by(duplicate_of=issue_id).update({"duplicate_of": None})
        db.delete(issue)
        db.commit()
        return {"message": "deleted"}


app.include_router(router)