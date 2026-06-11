# Spec: SQLite as Source of Truth for Google Sheets Sync

This specification outlines the transition of the Google Sheets synchronization layer to use the SQLite database as its master source of truth, instead of pushing transient in-memory scraper results directly.

## 1. Goal
Modify the scraper pipeline so that:
1. Newly scraped credit programs are stored/updated in SQLite first.
2. The entire up-to-date master dataset is read from SQLite.
3. This master dataset is then pushed to Google Sheets, ensuring the spreadsheet remains a complete, synchronized mirror of our local database.
4. Google Sheets columns remain exactly as they are currently configured.

## 2. Technical Modifications

### A. Database Layer (`utils/db.py`)
We will modify the existing `utils/db.py` to:
- Configure `SessionLocal` with `expire_on_commit=False` so that retrieved SQLite records can have their properties accessed after a transaction session is committed and closed.
- Add a `.to_row()` method to `CreditRecord` containing the same columns and ordering expected by Google Sheets. This allows `CreditRecord` instances to be duck-typed directly as a replacement for `CreditProgram` objects in the sheets manager.
- Implement a `get_all_programs_from_db()` helper function to return all records currently in SQLite.

**Model Update:**
```python
class CreditRecord(Base):
    # ... [existing columns] ...

    def to_row(self) -> list:
        """Format the database record into the list structure Google Sheets expects."""
        return [
            self.provider,
            self.program_name,
            self.category,
            self.credit_amount,
            self.validity,
            self.eligibility,
            self.requires_vc,
            self.apply_url,
            self.notes,
            self.source_site,
        ]
```

**Session & Helper Updates:**
```python
SessionLocal = sessionmaker(autocommit=False, autoflush=False, expire_on_commit=False, bind=engine)

def get_all_programs_from_db() -> list[CreditRecord]:
    """Fetch all credit records from the SQLite database."""
    init_db()
    with db_session() as session:
        return session.query(CreditRecord).all()
```

### B. Scraper Pipeline (`pipeline.py`)
Modify `run_pipeline()` in `pipeline.py` within the database-writing block:
```python
    else:
        # 1. Update SQLite database first
        push_programs_to_db(unique_programs)
        
        # 2. Retrieve master list from SQLite
        db_programs = get_all_programs_from_db()
        
        # 3. Mirror the master list to Google Sheets
        push_programs(db_programs)
        push_news(news_items)
        log_run(len(db_programs), 0, 0, len(news_items))
```

## 3. Verification Plan

1. **Unit Verification (`scratch/test_flow.py`)**:
   Create a temporary test script to verify that:
   - `get_all_programs_from_db()` returns valid records.
   - Calling `to_row()` on a retrieved `CreditRecord` yields matching values in the correct order.
   - Pushing `CreditRecord` instances to `push_programs` completes without type exceptions.
   - Clean up this test script immediately after completion.

2. **Integration Verification (`python run.py --now`)**:
   - Run the full pipeline in live mode.
   - Ensure the terminal output shows the SQLite database is updated first, and then the master list is successfully mirrored to Google Sheets.
