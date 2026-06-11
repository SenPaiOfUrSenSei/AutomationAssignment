# Implementation Plan: FastAPI Status and Programs Endpoints

This plan outlines the steps to build and integrate the FastAPI status server into the credits scraper project.

## Phase 1: Environment Setup
- [ ] Task 1.1: Install `fastapi` and `uvicorn` in the python environment.
- [ ] Task 1.2: Add `fastapi` and `uvicorn` (with version tags) to `requirements.txt`.

## Phase 2: Database Layer (`utils/db.py`)
- [ ] Task 2.1: Import `DateTime` and `datetime` in `utils/db.py`.
- [ ] Task 2.2: Define the `PipelineRun` database model.
- [ ] Task 2.3: Modify `push_programs_to_db()` to track the last inserted program description and return `(inserted_count, last_inserted_program_str)`.
- [ ] Task 2.4: Implement `log_pipeline_run_to_db(total_programs, new_this_run, last_new_program)` helper.
- [ ] Task 2.5: Implement `get_latest_pipeline_run()` helper.

## Phase 3: Pipeline Integration (`pipeline.py`)
- [ ] Task 3.1: Import `log_pipeline_run_to_db` in `pipeline.py`.
- [ ] Task 3.2: Update the non-dry-run database-writing block in `run_pipeline()` to capture `push_programs_to_db` return values and log them using `log_pipeline_run_to_db`.

## Phase 4: Create FastAPI App (`api.py`)
- [ ] Task 4.1: Create `api.py` and initialize the FastAPI app.
- [ ] Task 4.2: Expose the `GET /status` endpoint querying `get_latest_pipeline_run()` and returning the required JSON format.
- [ ] Task 4.3: Expose the `GET /programs` endpoint querying `get_all_programs_from_db()` and returning serialized list of credit programs.

## Phase 5: CLI Server Integration (`run.py`)
- [ ] Task 5.1: Add `--serve` and `--port` command line arguments to the arg parser.
- [ ] Task 5.2: Implement background thread execution of the scraper scheduler loop.
- [ ] Task 5.3: Integrate `uvicorn.run()` on the main thread when `--serve` is specified.

## Phase 6: Testing & Verification
- [ ] Task 6.1: Run the server in the background: `python run.py --serve --port 8080`.
- [ ] Task 6.2: Test `/status` endpoint via curl and check the JSON structure.
- [ ] Task 6.3: Test `/programs` endpoint via curl and verify the list of programs.
- [ ] Task 6.4: Terminate the background server process.
- [ ] Task 6.5: Commit all implementation changes to git.
