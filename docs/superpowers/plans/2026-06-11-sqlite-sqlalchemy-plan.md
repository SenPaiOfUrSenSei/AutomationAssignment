# Implementation Plan: SQLite as Single Source of Truth for Google Sheets

This plan outlines the step-by-step tasks to transition the pipeline so that Google Sheets syncs from the master SQLite database records instead of directly from memory.

## Phase 1: Database Layer Updates (`utils/db.py`)
- [ ] Task 1.1: Add `to_row(self)` method to `CreditRecord` to allow duck-typing with `CreditProgram`.
- [ ] Task 1.2: Configure `SessionLocal` with `expire_on_commit=False` to allow accessing database model attributes after session closing.
- [ ] Task 1.3: Implement the `get_all_programs_from_db()` helper function to query and return all SQLite records.

## Phase 2: Pipeline Integration (`pipeline.py`)
- [ ] Task 2.1: Import `get_all_programs_from_db` in `pipeline.py`.
- [ ] Task 2.2: Update the database-writing block of `run_pipeline()` to upsert SQLite first, fetch all database records, and then pass them to `push_programs(db_programs)`.

## Phase 3: Testing & Verification
- [ ] Task 3.1: Create temporary unit/integration test script `scratch/test_flow.py` asserting `to_row()` correctness and type compatibility.
- [ ] Task 3.2: Run the temporary test script and verify it passes.
- [ ] Task 3.3: Run the scraper pipeline via `python run.py --now` and verify all 117 records in the SQLite master database are pushed to Google Sheets.
- [ ] Task 3.4: Clean up the temporary test script and test database files.
- [ ] Task 3.5: Commit changes to git.
