import sys
from storage import load_issues
from validator import validate_issue
from tracker import IssueTracker

path = sys.argv[1] if len(sys.argv) > 1 else "data/issues.json"

try:
    issues = load_issues(path)
except (OSError, ValueError) as error:
    sys.exit(f"Could not load {path}: {error}")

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