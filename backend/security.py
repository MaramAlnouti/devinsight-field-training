"""Password hashing, current user and permission rules."""
import hashlib
import hmac
import secrets

from fastapi import HTTPException, Request

from backend.database import SessionLocal
from backend.models import User

ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    if not stored:
        return False
    salt, expected = stored.split(":")
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS)
    return hmac.compare_digest(digest.hex(), expected)


def get_user(request: Request) -> User | None:
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    with SessionLocal() as db:
        return db.get(User, user_id)


def require_user(request: Request) -> User:
    user = get_user(request)
    if user is None:
        raise HTTPException(401, "Please log in")
    return user


# Which fields each role may change
def editable_fields(user, issue) -> set[str]:
    if user.role == "reviewer":
        return {"title", "description", "priority", "status"}
    if user.role == "developer":
        return {"status"}
    if user.role == "reporter" and issue.reporter_id == user.id:
        return {"title", "description"}
    return set()
