from fastapi import FastAPI
from utils.db import get_latest_pipeline_run, get_all_programs_from_db

app = FastAPI(title="ArisX Credits Scraper API")


@app.get("/status")
def read_status():
    latest = get_latest_pipeline_run()
    if not latest:
        return {
            "last_run": None,
            "total_programs": 0,
            "new_this_run": 0,
            "last_new_program": "No runs recorded yet",
        }

    last_new_program_str = (
        latest.last_new_program
        if latest.new_this_run > 0
        else "No new programs in last run"
    )

    return {
        "last_run": latest.timestamp.strftime("%Y-%m-%dT%H:%M:%S"),
        "total_programs": latest.total_programs,
        "new_this_run": latest.new_this_run,
        "last_new_program": last_new_program_str,
    }


@app.get("/programs")
def read_programs():
    records = get_all_programs_from_db()
    return [
        {
            "id": r.id,
            "provider": r.provider,
            "program_name": r.program_name,
            "priority_score": r.priority_score,
            "category": r.category,
            "credit_amount": r.credit_amount,
            "validity": r.validity,
            "eligibility": r.eligibility,
            "requires_vc": r.requires_vc,
            "apply_url": r.apply_url,
            "notes": r.notes,
            "source_site": r.source_site,
            "first_seen": r.first_seen.isoformat() if r.first_seen else None,
            "last_updated": r.last_updated.isoformat() if r.last_updated else None,
        }
        for r in records
    ]
