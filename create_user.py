"""Create a user, or set a new password and role. Run: python create_user.py"""
from getpass import getpass

from backend.database import Base, SessionLocal, engine
from backend.models import User
from backend.security import hash_password

Base.metadata.create_all(engine)

username = input("Username: ").strip()
role = input("Role (reporter / reviewer / developer): ").strip()
password = getpass("Password (hidden, at least 8 characters): ")

if not username or role not in ("reporter", "reviewer", "developer") or len(password) < 8:
    raise SystemExit("Not saved: check the username, role and password length.")

with SessionLocal() as db:
    user = db.query(User).filter_by(username=username).first() or User(username=username)
    user.role = role
    user.password_hash = hash_password(password)
    db.add(user)
    db.commit()
print(f"Saved user {username} ({role})")
