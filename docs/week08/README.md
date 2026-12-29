# Week 08 - Final Delivery

Student: Maram Alnouti (individual work)

- Live application: https://devinsight-maram.onrender.com
- CI test runs: https://github.com/MaramAlnouti/devinsight-field-training/actions
- Release: `v1.0`
- [Demonstration plan](demo.md) and [commit history](commits.txt)

## Setup, run and test
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python create_user.py
    python -m uvicorn backend.main:app --reload
    python -m pytest

## Architecture
Browser → FastAPI (web pages and JSON API) → SQLite locally or Neon PostgreSQL online.
The classifier and the similarity check run inside the FastAPI process.
See the [diagrams](../week02/diagrams.md).

| File | Purpose |
|---|---|
| `backend/main.py` | Application setup and JSON API |
| `backend/web.py` | Web pages |
| `backend/security.py` | Passwords, login and permissions |
| `backend/models.py`, `database.py` | Tables and connection |
| `backend/services.py`, `ai.py` | Shared actions, prediction and similarity |

## Database
- `users`: id, username (unique), password_hash, role
- `issues`: id, title, description, priority, status, category, reporter_id (FK users),
  duplicate_of (FK issues), close_reason

## API (login required except `/health`)
| Method | Path | Purpose |
|---|---|---|
| GET | /health | Health check |
| GET, POST | /issues | List or create |
| GET | /issues/{id} | Details |
| GET | /issues/{id}/similar | Duplicate suggestions |
| PATCH | /issues/{id} | Update (by role) |
| DELETE | /issues/{id} | Delete (reviewer) |

The week 3 API document is historical; this table is the current version.

## Model
[Dataset and method](../../ml/README.md) · [Evaluation](../../ml/results.md).
Test accuracy is 0.40 against a 0.23 baseline on 30 examples, so predictions are only suggestions.

## Deployment
See [week 07](../week07/README.md).

## Requirements audit
Requirements are from the [SRS](../week02/SRS.md). Test names are in `tests/test_app.py`.

| ID | Feature | Evidence | Status |
|---|---|---|---|
| FR1 | Submit an issue | test_normal_workflow | Done |
| FR2 | Empty title rejected | test_invalid_input | Done |
| FR3 | Reviewer sets priority | test_normal_workflow | Done |
| FR4 | Developer changes status | test_normal_workflow | Done |
| FR5 | Search and sort | test_search_filter_and_sort | Done |
| FR6 | Close duplicate with reason | test_close_duplicate_saves_reason | Done |
| FR7 | Summary by priority and status | test_summary_counts_all_issues | Done |
| FR8 | Category prediction | [screenshot](../week06/1_category.png), test_normal_workflow (fixed fake model) | Done, low accuracy |
| FR9 | Duplicate suggestions | test_duplicate_suggestion | Done |
| FR10 | Login and roles | test_login_is_required, test_role_is_checked | Done |
| FR11 | View, edit, reviewer deletes | test_role_is_checked | Done |
| FR12 | Filter by status | test_search_filter_and_sort | Done |
| FR13 | Data survives restart | [redeploy check](../week07/README.md) | Done |
| NFR1 | Search under 2 seconds for 1000 issues | test_search_is_fast_with_1000_issues | Met in test environment (SQLite), not measured online |
| NFR2 | Clear error messages | test_invalid_input, [screenshot](../week04/2_error.png) | Done |
| NFR3 | No secrets in the repository | Environment variables, `.gitignore` | Done |

## Defect found in the final audit
FR7 was incomplete: the list page showed only some counts, for the filtered issues.
A summary of all issues by priority and status was added and tested.

## Individual contribution
The project was done by one student, with AI assistance. The commit history is in
[commits.txt](commits.txt).

## Known limitations
- No limit on repeated login attempts, no password reset, no CSRF token.
- The classifier is weak and similarity compares words, not meaning.
- Reviewer and developer accounts are created from the command line.
- The free hosting sleeps, so the first request can be slow.

## Possible improvements
A larger dataset, login rate limiting, CSRF protection and pagination.
