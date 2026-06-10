# Implementation Plan: startupcredits.dev Scraper

This document outlines the step-by-step implementation tasks required to integrate the new scraper for `https://www.startupcredits.dev/` into the pipeline.

---

## Phase 1: Local Prototyping & Testing
### Task 1.1: Create Test Scratch Script
* Create a temporary Python script at `scratch/test_startupcredits.py` (relative to conversation workspace or in the main workspace's `scratch/` directory) to verify that we can fetch and parse the JS data file successfully.
* Implement fetch logic and the regex-based JSON-LD converter.
* Verify that the JSON array can be loaded without exceptions.
* Print the first parsed item to confirm data mapping accuracy.

### Task 1.2: Execute & Validate Scratch Script
* Run the scratch script using the `run_command` tool.
* Validate all parsed attributes against the `CreditProgram` model.
* Fix any regex or JSON parsing anomalies.

---

## Phase 2: Implementation of Scraper Module
### Task 2.1: Write Scraper File
* Create `scrapers/scraper_startupcredits.py`.
* Copy the verified prototype parsing/mapping code into a public `scrape() -> list[CreditProgram]` function.
* Add comprehensive try-except error handling for fetch, JS parsing, and record instantiation.
* Return an empty list `[]` gracefully upon critical errors.

---

## Phase 3: Pipeline Integration
### Task 3.1: Register Scraper in pipeline.py
* Open `pipeline.py`.
* Import the new `scrape` function from `scrapers.scraper_startupcredits`.
* Append the tuple `("startupcredits.dev", scrape_startupcredits)` to the `scrapers` list inside `run_pipeline()`.

---

## Phase 4: Final Validation & Cleanup
### Task 4.1: Execute Pipeline Dry Run
* Run `python run.py --dry-run` or verify via the pipeline to check that all scrapers run, the deduplication succeeds, and the output matches the expected console table representation.
* Ensure no regression is introduced to other scraper files.

### Task 4.2: Scratch File Disposal
* Delete `scratch/test_startupcredits.py` to leave the codebase clean.
