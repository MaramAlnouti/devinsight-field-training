import time

from backend.database import SessionLocal
from backend.models import Issue


def test_health(anonymous):
    assert anonymous.get("/health").json() == {"status": "ok"}


def test_normal_workflow(login):
    reporter, developer, reviewer = login("rep"), login("dev"), login("rev")

    created = reporter.post("/issues", json={"title": "Login button does not work"})
    assert created.status_code == 201
    assert created.json()["category"] == "ui"
    url = f"/issues/{created.json()['id']}"

    assert developer.patch(url, json={"status": "in_progress"}).status_code == 200
    assert reviewer.patch(url, json={"priority": "high"}).status_code == 200

    issue = reporter.get(url).json()
    assert (issue["status"], issue["priority"]) == ("in_progress", "high")


def test_invalid_input(login):
    reporter = login("rep")
    assert reporter.post("/issues", json={"title": "   "}).status_code == 422
    assert reporter.post("/issues", json={"title": "a" * 201}).status_code == 422
    assert reporter.get("/issues/999").status_code == 404


def test_login_is_required(anonymous):
    assert anonymous.get("/issues").status_code == 401
    assert anonymous.post("/issues", json={"title": "x"}).status_code == 401


def test_wrong_password(anonymous):
    response = anonymous.post("/ui/login", data={"username": "rep", "password": "wrong"})
    assert response.status_code == 401


def test_role_is_checked(login):
    reporter = login("rep")
    issue_id = reporter.post("/issues", json={"title": "Page is slow"}).json()["id"]
    assert reporter.delete(f"/issues/{issue_id}").status_code == 403
    assert reporter.patch(f"/issues/{issue_id}", json={"priority": "high"}).status_code == 403
    assert login("rev").delete(f"/issues/{issue_id}").status_code == 200


def test_duplicate_suggestion(login):
    reporter = login("rep")
    reporter.post("/issues", json={"title": "Login button does not work"})
    second = reporter.post("/issues", json={"title": "Login button is broken"}).json()["id"]
    similar = reporter.get(f"/issues/{second}/similar").json()
    assert similar[0]["title"] == "Login button does not work"


def test_sign_up_creates_reporter_only(anonymous):
    form = {"username": "newuser", "password": "long-password", "role": "reviewer"}
    response = anonymous.post("/ui/register", data=form)
    assert "newuser (reporter)" in response.text


def test_sign_up_rejects_bad_input(anonymous):
    taken = {"username": "rep", "password": "long-password"}
    short = {"username": "newuser", "password": "123"}
    assert anonymous.post("/ui/register", data=taken).status_code == 400
    assert anonymous.post("/ui/register", data=short).status_code == 400


def add_issue(reporter_id=1, **fields):
    with SessionLocal() as db:
        issue = Issue(reporter_id=reporter_id, **fields)
        db.add(issue)
        db.commit()
        return issue.id


def test_search_filter_and_sort(login):
    add_issue(title="Alpha page", priority="low")
    add_issue(title="Beta page", priority="high")
    add_issue(title="Gamma menu", priority="medium", status="closed")
    client = login("rep")

    found = client.get("/ui?q=page").text
    assert "Alpha page" in found and "Gamma menu" not in found
    closed = client.get("/ui?status=closed").text
    assert "Gamma menu" in closed and "Alpha page" not in closed
    ordered = client.get("/ui?sort=priority").text
    assert ordered.index("Beta page") < ordered.index("Gamma menu") < ordered.index("Alpha page")


def test_summary_counts_all_issues(login):
    add_issue(title="One", priority="high")
    add_issue(title="Two", priority="low", status="closed")
    page = login("rep").get("/ui?q=One").text  # summary ignores the search
    for expected in ["high: 1", "medium: 0", "low: 1", "open: 1", "closed: 1"]:
        assert expected in page


def test_close_duplicate_saves_reason(login):
    original = add_issue(title="Login fails")
    copy = add_issue(title="Login fails again")
    reviewer = login("rev")
    reviewer.post(f"/ui/{copy}/duplicate", data={"original_id": original})
    issue = reviewer.get(f"/issues/{copy}").json()
    assert issue["status"] == "closed"
    assert issue["close_reason"] == f"Duplicate of issue #{original}"


def test_search_is_fast_with_1000_issues(login):
    with SessionLocal() as db:
        db.add_all([Issue(reporter_id=1, title=f"Sample issue {n}") for n in range(1000)])
        db.commit()
    client = login("rep")
    start = time.perf_counter()
    response = client.get("/ui?q=issue 99")
    elapsed = time.perf_counter() - start
    print(f"search time: {elapsed:.3f}s")
    assert response.status_code == 200
    assert elapsed < 2
