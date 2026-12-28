from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.database import Base, SessionLocal, engine
from backend.models import Issue, User

Base.metadata.create_all(engine)
app = FastAPI()


class NewUser(BaseModel):
    username: str = Field(min_length=1)
    role: Literal["reporter", "reviewer", "developer"]


class NewIssue(BaseModel):
    title: str = Field(min_length=1)
    description: str = ""
    reporter_id: int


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