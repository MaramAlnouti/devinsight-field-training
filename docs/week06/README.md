# Week 06 - Intelligent System Integration and Secure Development

Student: Maram Alnouti

## Run
    pip install -r requirements.txt
    python create_user.py
    python -m uvicorn backend.main:app --reload

Open http://127.0.0.1:8000/ui and log in.

## AI features
- The saved model (`ml/model.joblib`) predicts the category of every new issue.
- Possible duplicates are found with TF-IDF and cosine similarity (threshold 0.3).
- Both are suggestions. A reviewer decides whether to close a duplicate.

## Roles
| Action | Reporter | Developer | Reviewer |
|---|---|---|---|
| View, search, create | yes | yes | yes |
| Edit title and description | own issues | no | yes |
| Change status | no | yes | yes |
| Change priority | no | no | yes |
| Close duplicate, delete | no | no | yes |

## Security measures
- Passwords are stored as salted PBKDF2 hashes.
- Login uses a signed session cookie (SameSite=Lax).
- Roles are checked on the server for both pages and API.
- The reporter is taken from the session, not from the request.
- Input length and allowed values are validated.
- SQL is built by SQLAlchemy and HTML output is escaped by Jinja.
- `SECRET_KEY` and `DATABASE_URL` come from environment variables.
- Users are created from the command line, so nobody can register as a reviewer.

## Privacy
Only a username, a password hash and a role are stored about a user.

## Known limitations
- No limit on repeated login attempts.
- No CSRF token; protection relies on SameSite cookies.
- The classifier is weak (see `ml/results.md`), and similarity compares words, not meaning.

## Changes from earlier weeks
`POST /users` was removed; users are now created with `create_user.py`. All issue endpoints require login.
## Screenshots
![Predicted category](1_category.png)
![Possible duplicates](2_duplicates.png)
![Closed as duplicate](3_closed.png)
![Developer can change status only](4_developer.png)
