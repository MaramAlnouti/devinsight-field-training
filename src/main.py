from validator import validate_issue
from tracker import IssueTracker

issues = [
    {"id": 1, "title": "Login button does not work", "priority": "high", "status": "open"},
    {"id": 2, "title": "Typo on home page", "priority": "low", "status": "closed"},
    {"id": 3, "title": "Page loads slowly", "priority": "medium", "status": "open"},
    {"id": 4, "title": "App crashes on save", "priority": "high", "status": "in_progress"},
    {"id": 5, "title": "Wrong date format", "priority": "low", "status": "open"},
    {"id": 6, "title": "", "priority": "high", "status": "open"},
]

# 1) Validate
valid_issues = []
seen_ids = set()

for issue in issues:
    try:
        validate_issue(issue, seen_ids)
    except ValueError as error:
        print(f"Rejected {issue.get('id')}: {error}")
    else:
        valid_issues.append(issue)
        seen_ids.add(issue["id"])

# 2) Search and sort
tracker = IssueTracker(valid_issues)

print("Find ID 2:", tracker.find_by_id(2))
print("Find ID 99:", tracker.find_by_id(99))
print("Search 'login':", tracker.search_title("login"))

print("Sorted by priority:")
for issue in tracker.sort_by_priority():
    print(issue["id"], issue["priority"], issue["title"])

print("Summary:", tracker.summary())