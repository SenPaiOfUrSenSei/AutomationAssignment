# Spec: FastAPI Status and Programs Endpoints

This specification outlines the design and integration of a local FastAPI/Uvicorn server with endpoints to fetch scraper status and program listings, running concurrently with the scheduling loop under new CLI flags.

## 1. Goal
- Expose a `GET /status` API endpoint returning pipeline run stats: last run time, total programs count, count of new programs found in the last run, and details of the last new program found (with placeholder text if none were found).
- Expose a `GET /programs` API endpoint returning a JSON list of all master program records in SQLite.
- Support running the API server and scheduler together using the CLI command:
  ```bash
  python run.py --serve          # runs scheduler + API server together (default port: 8000)
  python run.py --serve --port 8080   # custom port
  ```

## 2. Component Design

### A. Database Layer (`utils/db.py`)
We will define a new model and helper functions to store and retrieve metadata about pipeline runs:

1. **`PipelineRun` Model**:
   - `id`: Integer, primary key
   - `timestamp`: DateTime, default=datetime.utcnow
   - `total_programs`: Integer, count of programs after run
   - `new_this_run`: Integer, count of new programs inserted
   - `last_new_program`: String, description format: `"{provider} {program_name} — {credit_amount}"` (null if `new_this_run == 0`)

2. **Upsert Logic Update**:
   - Update `push_programs_to_db` to return `(inserted_count, last_new_program_str)`.
   - Track the last inserted program description string inside the loop.

3. **Status Logging Helpers**:
   - `log_pipeline_run_to_db(total_programs, new_this_run, last_new_program)`: create and commit a new `PipelineRun` record.
   - `get_latest_pipeline_run()`: query and return the last logged run.

### B. FastAPI App (`api.py`)
Create a new file `api.py` implementing the endpoints:

- **`/status`**:
  - Queries `get_latest_pipeline_run()`.
  - Returns:
    ```json
    {
      "last_run": "YYYY-MM-DDTHH:MM:SS",
      "total_programs": 34,
      "new_this_run": 2,
      "last_new_program": "Groq Startup Program — $5,000"
    }
    ```
  - If `new_this_run == 0`, returns `"No new programs in last run"` for `last_new_program`.

- **`/programs`**:
  - Queries `get_all_programs_from_db()`.
  - Returns a serialized list of `CreditRecord` rows.

### C. Pipeline Integration (`pipeline.py`)
Log a run's status after completing the database and Google Sheets write steps in `run_pipeline()`:
```python
    else:
        new_count, last_new = push_programs_to_db(unique_programs)
        db_programs = get_all_programs_from_db()
        push_programs(db_programs)
        push_news(news_items)
        log_run(len(db_programs), 0, 0, len(news_items))
        
        # Log status metadata
        log_pipeline_run_to_db(len(db_programs), new_count, last_new)
```

### D. CLI Integration (`run.py`)
Add support for concurrent execution:
- Define `--serve` and `--port` CLI arguments.
- If `--serve` is active:
  - Spawn a background daemon thread that runs the scheduler job loop.
  - Run `uvicorn.run("api:app", host="0.0.0.0", port=args.port, log_level="info")` on the main thread.

## 3. Verification Plan

- Start the server on a test port: `python run.py --serve --port 8080`.
- Verify endpoints respond correctly via `curl`:
  - `curl http://localhost:8080/status`
  - `curl http://localhost:8080/programs`
- Terminate the server process and commit changes.
