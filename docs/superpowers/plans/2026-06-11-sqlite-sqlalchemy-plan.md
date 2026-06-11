# Implementation Plan: SQLite and SQLAlchemy Integration

This plan outlines the step-by-step implementation tasks to integrate SQLite and SQLAlchemy into the credits scraper pipeline.

## Phase 1: Environment Setup
- [ ] Task 1.1: Install `SQLAlchemy` in the local python environment.
- [ ] Task 1.2: Add `SQLAlchemy` (and version) to `requirements.txt` to keep dependencies clean.

## Phase 2: Database Layer (`utils/db.py`)
- [ ] Task 2.1: Create `utils/db.py`.
- [ ] Task 2.2: Define the SQLAlchemy `Base` and the `CreditRecord` model matching the specification (including core columns, extended columns, and `dedup_key` with a unique index).
- [ ] Task 2.3: Define engine, `SessionLocal`, and the transaction-scoped `db_session()` context manager.
- [ ] Task 2.4: Implement `init_db()` to automatically create tables.
- [ ] Task 2.5: Implement `push_programs_to_db(programs: list)` containing bulk lookup, upsert logic, and tracking of inserts vs updates.

## Phase 3: Pipeline Integration (`pipeline.py`)
- [ ] Task 3.1: Import `push_programs_to_db` in `pipeline.py`.
- [ ] Task 3.2: Integrate the database push in `run_pipeline()` step 5 (within the `else` branch of `dry_run` / `json_output`).

## Phase 4: Testing & Verification
- [ ] Task 4.1: Write the test script `scratch/test_db.py` simulating database insertion, data updating, new additions, and verifying counts and default timestamps.
- [ ] Task 4.2: Execute `python scratch/test_db.py` and verify all tests pass.
- [ ] Task 4.3: Execute `python run.py --dry-run` to verify CLI command and pipeline integrity.
- [ ] Task 4.4: Run a local pipeline invocation to verify end-to-end execution.

## Phase 5: Cleanup & Commit
- [ ] Task 5.1: Clean up any test database files.
- [ ] Task 5.2: Commit the codebase changes.
