"""Actions shared by the API and the web pages."""
from backend.ai import predict_category
from backend.models import Issue


def create_issue(db, user, title, description):
    issue = Issue(
        title=title,
        description=description,
        reporter_id=user.id,  # taken from the login, never from the client
        category=predict_category(f"{title} {description}"),
    )
    db.add(issue)
    db.commit()
    return issue


def delete_issue(db, issue):
    db.query(Issue).filter_by(duplicate_of=issue.id).update({"duplicate_of": None})
    db.delete(issue)
    db.commit()
