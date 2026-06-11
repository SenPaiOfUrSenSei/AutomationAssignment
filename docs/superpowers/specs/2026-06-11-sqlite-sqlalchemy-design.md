# SQLite and SQLAlchemy Integration Spec

This specification outlines the architecture, database schema, transaction management, deduplication/upsert workflow, and testing strategies for integrating SQLite and SQLAlchemy into the scraper pipeline.

## 1. Goal
Add SQLite storage as a local database repository for scraped credits.
- Must keep all existing functionality (Google Sheets sync, news fetching, notifications) exactly as is.
- Must support deduplication: when a credit program already exists, update its details; otherwise, append/insert a new record. Uniqueness is defined by the `dedup_key` (constructed from lowercased and stripped `provider` and `program_name`).
- Must skip writes during `--dry-run` and `--json` runs.
- Must allow setting the database file path via the `.env` file using the `SQLITE_DB_PATH` key, defaulting to `credits.db` in the project root.

## 2. Architecture & Components

We will introduce a new module `utils/db.py` to isolate database-specific concerns:

```
+-------------------------------------------------------------+
|                         pipeline.py                         |
|   Coordinates scraping -> dedups -> writes to Sheets & DB   |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                          utils/db.py                        |
|   Manages SQLAlchemy engine, session, model, & upsert logic |
+-------------------------------------------------------------+
```

## 3. Database Schema

We define the `CreditRecord` SQLAlchemy model representing the `credits` table. It contains the core requested fields, audit fields, and extended fields from the scraper dataclass:

```python
from sqlalchemy import Column, Integer, String, Date
from sqlalchemy.orm import declarative_base
from datetime import date

Base = declarative_base()

class CreditRecord(Base):
    __tablename__ = "credits"

    # Primary key
    id = Column(Integer, primary_key=True)

    # Unique identifier matching the scraper dedup key
    dedup_key = Column(String, unique=True, nullable=False, index=True)

    # Core fields
    provider = Column(String, nullable=False)
    program_name = Column(String, nullable=False)
    credit_amount = Column(String)
    apply_url = Column(String)

    # Audit fields
    first_seen = Column(Date, default=date.today)
    last_updated = Column(Date, default=date.today, onupdate=date.today)

    # Extended scraper fields
    category = Column(String)
    validity = Column(String)
    eligibility = Column(String)
    requires_vc = Column(String)
    notes = Column(String)
    source_site = Column(String)

    def __repr__(self) -> str:
        return f"<CreditRecord(provider='{self.provider}', program_name='{self.program_name}')>"
```

## 4. Connection & Session Management

Database connections and sessions are handled in `utils/db.py`:

- **Path configuration**: Engine URL is configured via environment variable `SQLITE_DB_PATH`.
- **Automatic table creation**: An `init_db()` helper checks and initializes tables if they are absent.
- **Session context manager**: A `db_session()` context manager wraps DB sessions to ensure automatic commits on success and clean rollbacks on failure.

```python
import os
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DB_PATH = os.getenv("SQLITE_DB_PATH", "credits.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(engine)

@contextmanager
def db_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
```

## 5. Deduplication and Upsert Logic

Deduplication will resolve records in bulk to minimize database round trips:

```python
def push_programs_to_db(programs: list):
    """Upsert all scraped programs into the SQLite database."""
    init_db()
    
    if not programs:
        return
        
    inserted_count = 0
    updated_count = 0
    incoming_keys = [p.dedup_key for p in programs]
    
    with db_session() as session:
        # Fetch matching existing records
        existing_records = session.query(CreditRecord).filter(CreditRecord.dedup_key.in_(incoming_keys)).all()
        existing_map = {r.dedup_key: r for r in existing_records}
        
        for p in programs:
            key = p.dedup_key
            if key in existing_map:
                # Update existing record (last_updated will update via onupdate default)
                record = existing_map[key]
                record.provider = p.provider
                record.program_name = p.program_name
                record.credit_amount = p.credit_amount
                record.apply_url = p.apply_url
                record.category = p.category
                record.validity = p.validity
                record.eligibility = p.eligibility
                record.requires_vc = p.requires_vc
                record.notes = p.notes
                record.source_site = p.source_site
                updated_count += 1
            else:
                # Insert new record
                new_record = CreditRecord(
                    dedup_key=key,
                    provider=p.provider,
                    program_name=p.program_name,
                    credit_amount=p.credit_amount,
                    apply_url=p.apply_url,
                    category=p.category,
                    validity=p.validity,
                    eligibility=p.eligibility,
                    requires_vc=p.requires_vc,
                    notes=p.notes,
                    source_site=p.source_site
                )
                session.add(new_record)
                inserted_count += 1
                
    from rich.console import Console
    console = Console()
    console.print(f"[bold green]✓ SQLite: {inserted_count} new rows inserted, {updated_count} updated[/bold green]")
```

## 6. Pipeline Integration

In `pipeline.py`, we import and invoke `push_programs_to_db` within the database-writing (non-dry-run) block of `run_pipeline()`:

```python
    else:
        push_programs(unique_programs)
        push_programs_to_db(unique_programs)
        push_news(news_items)
        log_run(len(unique_programs), 0, 0, len(news_items))
```

## 7. Verification Plan

We will create a test script `scratch/test_db.py` that executes the following test flow:
1. Configures `SQLITE_DB_PATH` to `test_credits.db`.
2. Runs `push_programs_to_db` with two mock `CreditProgram` instances. Checks that they are inserted and that `first_seen` and `last_updated` are set.
3. Modifies one field and adds a third program. Runs `push_programs_to_db` again. Checks that there are 3 total records, the update applied correctly, and the new record inserted successfully.
4. Cleans up `test_credits.db`.

We will also verify CLI integration by running `python run.py --dry-run` and ensuring the pipeline completes without database writes.
