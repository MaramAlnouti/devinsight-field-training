from validator import validate_issue
issues = [
    {"id": 1, "title": "Login button does not work", "priority": "high", "status": "open"},
    {"id": 2, "title": "Typo on home page", "priority": "low", "status": "closed"},
    {"id": 6, "title": "", "priority": "high", "status": "open"},
]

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

for issue in valid_issues:
    print(issue["id"], issue["title"])