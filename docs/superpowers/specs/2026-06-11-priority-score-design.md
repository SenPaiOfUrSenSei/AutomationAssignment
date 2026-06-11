# Spec: Credit Program Priority Score

This specification outlines the design, formula, database schema additions, Google Sheets integration, and API sorting updates for adding a "Priority Score" column to the arisx-credits-scraper project.

## 1. Goal
- Calculate a priority score (0-100) for each credit program based on: credit amount, eligibility difficulty, validity duration, and VC requirement.
- Add `priority_score` to the SQLite database schema under the `credits` table.
- Insert "Priority Score" as the 3rd column in the Google Sheets Credits Tracker.
- Recreate the SQLite database from scratch to clean up table layouts.
- Return the priority score in the `/programs` API response, sorted in descending order (highest score first).

## 2. Component Design

### A. Priority Score Algorithm (`utils/db.py`)
Implement a helper function to calculate the score:

1. **Credit Amount (50% weight)**:
   - Extract maximum numeric value.
   - `>= 100k` -> 100 points, `>= 50k` -> 80 points, `>= 10k` -> 60 points, `>= 5k` -> 40 points, `>= 1k` -> 20 points, fallback -> 10 points.
2. **VC Requirement (20% weight)**:
   - `"No"` VC required -> 100 points, `"Preferred"`/`"Optional"` -> 60 points, `"Yes"` -> 20 points, fallback -> 40 points.
3. **Validity (15% weight)**:
   - `>= 2 years`/`"lifetime"`/`"no expiry"` -> 100 points, `1 year`/`12-18 months` -> 80 points, `3-6 months` -> 50 points, fallback -> 30 points.
4. **Eligibility (15% weight)**:
   - `"any"`/`"all"`/`"no restriction"` -> 100 points, `"early stage"`/`"seed"` -> 70 points, `"vc backed"`/`"paying customer"` -> 30 points, fallback -> 50 points.

```python
# Score formula
final_score = int(0.50 * credit_score + 0.20 * vc_score + 0.15 * validity_score + 0.15 * eligibility_score)
```

### B. Database Schema & Queries (`utils/db.py`)
- Add `priority_score = Column(Integer, default=0, nullable=False)` to `CreditRecord`.
- Update `push_programs_to_db` to calculate and assign `priority_score` on insert/update.
- Update `CreditRecord.to_row()` to place `self.priority_score` in the 3rd index.
- Update `get_all_programs_from_db()` to sort by `CreditRecord.priority_score.desc()`.

### C. Google Sheets Integration (`utils/models.py`, `sheets/sheets_manager.py`)
- Add `"Priority Score"` as the 3rd item in `SHEET_HEADERS` in `utils/models.py`.
- In `sheets_manager.py`, update:
  - Line 90: range change from `J` to `K` (e.g. `A{row_num}:K{row_num}`).
  - Line 182: format range change from `A1:J1` to `A1:K1`.

### D. API response serialization (`api.py`)
- Include `"priority_score"` in `/programs` JSON serialization.

## 3. Verification Plan

1. **Delete SQLite Database**: Delete `credits.db` locally.
2. **Execution**: Run `python run.py --now`. Verify:
   - Database is recreated with the `priority_score` column populated.
   - Google Sheets column 3 is "Priority Score", populated correctly.
3. **API server check**: Start server on port `8080` in background, verify `/programs` payload and descending priority sort via `curl`.
4. **Cleanup**: Terminate test server and commit code.
