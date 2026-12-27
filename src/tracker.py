from collections import Counter

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


class IssueTracker:
    def __init__(self, issues):
        self.issues = issues
        self.by_id = {issue["id"]: issue for issue in issues}

    def find_by_id(self, issue_id):
        return self.by_id.get(issue_id)

    def search_title(self, word):
        return [i for i in self.issues if word.lower() in i["title"].lower()]

    def sort_by_priority(self):
        return sorted(self.issues, key=lambda i: PRIORITY_ORDER[i["priority"]])

    def summary(self):
        return {
            "total": len(self.issues),
            "by_priority": dict(Counter(i["priority"] for i in self.issues)),
            "by_status": dict(Counter(i["status"] for i in self.issues)),
        }