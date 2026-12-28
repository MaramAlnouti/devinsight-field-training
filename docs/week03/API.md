# API Documentation - Week 03

Student: Maram Alnouti

## Setup
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python -m uvicorn backend.main:app --reload

The database file `devinsight.db` and its tables are created on first run.
Interactive docs: http://127.0.0.1:8000/docs

## Database
- `users`: id, username (unique), password_hash, role
- `issues`: id, title, description, priority, status, category, reporter_id, duplicate_of, close_reason

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | /users | Add a user |
| POST | /issues | Add an issue |
| GET | /issues | List issues |
| GET | /issues/{id} | Show one issue |
| PATCH | /issues/{id} | Update an issue |
| DELETE | /issues/{id} | Delete an issue |

## Sample requests and responses

### Create an issue
![Create](1_create.png)

### Get one issue
![Get](2_get_one.png)

### Update status
![Update](3_update.png)

### Issue not found (404)
![Not found](4_not_found.png)

### Invalid priority (422)
![Invalid](5_invalid.png)

### Delete an issue
![Delete](6_delete.png)

## Known limitations
Login and role checks are not implemented yet.