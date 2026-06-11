import os
from datetime import date, datetime
from contextlib import contextmanager
from sqlalchemy import Column, Integer, String, Date, DateTime, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from rich.console import Console

from utils.models import CreditProgram

console = Console()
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

    def __repr__(self) -> str:
        return f"<CreditRecord(provider='{self.provider}', program_name='{self.program_name}')>"


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    total_programs = Column(Integer, nullable=False)
    new_this_run = Column(Integer, nullable=False)
    last_new_program = Column(String)


DB_PATH = os.getenv("SQLITE_DB_PATH", "credits.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

# check_same_thread=False is safe because we manage session per request/transaction
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, expire_on_commit=False, bind=engine)


def init_db():
    """Create database tables if they do not exist."""
    Base.metadata.create_all(engine)


@contextmanager
def db_session():
    """Provide a transactional scope around a series of operations."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def push_programs_to_db(programs: list[CreditProgram]) -> tuple[int, str | None]:
    """Upsert all scraped programs into the SQLite database. Returns (inserted_count, last_inserted_program_str)."""
    init_db()

    if not programs:
        console.print("[yellow]SQLite: No programs to save[/yellow]")
        return 0, None

    inserted_count = 0
    updated_count = 0
    last_new_program = None
    incoming_keys = [p.dedup_key for p in programs]

    with db_session() as session:
        # Bulk query for existing records to minimize DB round trips
        existing_records = (
            session.query(CreditRecord)
            .filter(CreditRecord.dedup_key.in_(incoming_keys))
            .all()
        )
        existing_map = {r.dedup_key: r for r in existing_records}

        for p in programs:
            key = p.dedup_key
            if key in existing_map:
                # Update existing record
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
                    source_site=p.source_site,
                )
                session.add(new_record)
                inserted_count += 1
                last_new_program = f"{p.provider.strip()} {p.program_name.strip()} — {p.credit_amount.strip() if p.credit_amount else ''}"

    console.print(
        f"[bold green]✓ SQLite: {inserted_count} new rows inserted, {updated_count} updated[/bold green]"
    )
    return inserted_count, last_new_program


def get_all_programs_from_db() -> list[CreditRecord]:
    """Fetch all credit records from the SQLite database."""
    init_db()
    with db_session() as session:
        return session.query(CreditRecord).all()


def log_pipeline_run_to_db(total_programs: int, new_this_run: int, last_new_program: str | None):
    """Log the summary statistics of a scraper pipeline run."""
    init_db()
    with db_session() as session:
        run = PipelineRun(
            total_programs=total_programs,
            new_this_run=new_this_run,
            last_new_program=last_new_program,
        )
        session.add(run)


def get_latest_pipeline_run() -> PipelineRun | None:
    """Retrieve the metadata of the last completed pipeline run."""
    init_db()
    with db_session() as session:
        return session.query(PipelineRun).order_by(PipelineRun.id.desc()).first()
