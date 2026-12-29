# Week 07 - Testing and Free Deployment

Student: Maram Alnouti

**Live application:** https://devinsight-maram.onrender.com
**Health check:** https://devinsight-maram.onrender.com/health
**CI test runs:** https://github.com/MaramAlnouti/devinsight-field-training/actions

## Automated tests
    python -m pytest

The tests use a temporary SQLite database and a fixed fake model, so they never
touch real data or production credentials. They cover a normal workflow, invalid
input, denied access and duplicate suggestions.
GitHub Actions runs them on every push and pull request.

## Deployment
1. Create a free PostgreSQL project on Neon and copy the connection string.
2. Create the users: set `DATABASE_URL` locally and run `python create_user.py`.
3. Create a Render Web Service (Free) from this repository.
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
4. Set the environment variables in Render: `DATABASE_URL`, `SECRET_KEY`, `HTTPS_ONLY=1`.

No secrets are stored in the repository. The trained model is included in `ml/`.

## Cold start
The free Render service sleeps after a period without traffic. The first request
after that can take 50 seconds or more. Its local disk is temporary, so all
records are stored in Neon.

## Persistent data check
An issue was created from a phone, the service was redeployed manually, and the
issue was still there.

### 1. Issue created from another device
<img src="1_created.jpg" width="300">

### 2. Health check
<img src="2_health.jpg" width="300">

### 3. Logs
![Logs](3_logs.png)

### 4. Manual redeploy
![Redeploy](4_redeploy.png)

### 5. Record still exists after redeploy
<img src="5_after_redeploy.jpg" width="300">
