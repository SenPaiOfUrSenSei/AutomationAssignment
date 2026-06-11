# Implementation Plan: Credit Program Priority Score

This plan details the steps required to calculate, store, and sync the Priority Score column to SQLite and Google Sheets, and update the API response sorting.

## Phase 1: Database Layer (`utils/db.py`)
- [ ] Task 1.1: Import `re` in `utils/db.py`.
- [ ] Task 1.2: Add the `priority_score` column (`Column(Integer, default=0, nullable=False)`) to the `CreditRecord` model.
- [ ] Task 1.3: Update `CreditRecord.to_row()` to place `self.priority_score` at index 2 (the 3rd column).
- [ ] Task 1.4: Implement the `calculate_priority_score` scoring helper function using the weighted model.
- [ ] Task 1.5: Update `push_programs_to_db()` to calculate and assign `record.priority_score = score` on both insert and update paths.
- [ ] Task 1.6: Update `get_all_programs_from_db()` to query with `.order_by(CreditRecord.priority_score.desc())`.

## Phase 2: Google Sheets Integration (`utils/models.py` & `sheets/sheets_manager.py`)
- [ ] Task 2.1: Update `SHEET_HEADERS` in `utils/models.py` to insert `"Priority Score"` as the 3rd header.
- [ ] Task 2.2: Update the bulk update range in `sheets_manager.py` on line 90 from `J` to `K`.
- [ ] Task 2.3: Update the header formatting range in `sheets_manager.py` on line 182 from `J` to `K`.

## Phase 3: API Server Updates (`api.py`)
- [ ] Task 3.1: Update `/programs` in `api.py` to include `"priority_score"` in the JSON response dictionary.

## Phase 4: DB Reset & Verification
- [ ] Task 4.1: Delete the local SQLite database file `credits.db`.
- [ ] Task 4.2: Execute `python run.py --now` and check that the DB is successfully recreated and populated with priority scores, and Google Sheets includes the new column populated.
- [ ] Task 4.3: Start the server in the background: `python run.py --serve --port 8080`.
- [ ] Task 4.4: Verify `/programs` payload and descending sort order by querying it via curl.
- [ ] Task 4.5: Terminate the background server process.
- [ ] Task 4.6: Stage and commit all changes to git.
