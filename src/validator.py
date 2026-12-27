VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"open", "in_progress", "closed"}


def validate_issue(issue, seen_ids):
    issue_id = issue.get("id")
    title = issue.get("title")

    if not isinstance(issue_id, int) or issue_id <= 0:
        raise ValueError("ID must be a positive number")
    if issue_id in seen_ids:
        raise ValueError("ID is repeated")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Title is missing")
    if issue.get("priority") not in VALID_PRIORITIES:
        raise ValueError("Invalid priority")
    if issue.get("status") not in VALID_STATUSES:
        raise ValueError("Invalid status")