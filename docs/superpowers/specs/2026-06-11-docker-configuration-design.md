# Spec: Docker and Docker Compose Update

This specification outlines the updates to `docker-compose.yml` to expose the API server port, persist the SQLite database, and run the FastAPI server alongside the scheduler.

## 1. Goal
- Persist the SQLite `credits.db` database on the host machine to prevent data loss when the container is recreated.
- Expose port `8000` from the container to the host machine to allow querying the `/status` and `/programs` endpoints.
- Update the default command of the container to run the concurrent API server and scheduler (`run.py --serve`).

## 2. Component Design

### A. Docker Compose (`docker-compose.yml`)
We will modify the `scraper` service in `docker-compose.yml`:
- Add a `ports` mapping: `- "8000:8000"`.
- Add a new volume mount: `- ./credits.db:/app/credits.db` to mount the database file to the host.
- Update `command` to: `python run.py --serve`.

## 3. Verification Plan
- Run `docker compose config` to verify the configuration syntax is correct.
- Verify the ports, volumes, and command entries are correctly set.
