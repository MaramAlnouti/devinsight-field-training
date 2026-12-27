issues = [
    {"id": 1, "title": "Login button does not work", "priority": "high", "status": "open"},
    {"id": 2, "title": "Typo on home page", "priority": "low", "status": "closed"},
]

for issue in issues:
    print(issue["id"], issue["title"])