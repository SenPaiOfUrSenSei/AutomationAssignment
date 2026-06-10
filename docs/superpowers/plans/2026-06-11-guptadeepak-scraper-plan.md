# Implementation Plan: guptadeepak.com Scraper

This document outlines the step-by-step implementation tasks required to integrate the new scraper for `https://guptadeepak.com/startup-offers/programs` into the pipeline.

---

## Phase 1: Local Prototyping & Testing
### Task 1.1: Create Test Scratch Script
* Create a temporary Python script at `test_guptadeepak_temp.py` inside the project root to test fetching and parsing card HTML structure.
* Implement card selection and DOM parsing selectors for provider, program name, max value amount, description paragraph, chips, and review metadata.
* Print details for the first 5 programs to check mapping correctness.

### Task 1.2: Execute & Validate Scratch Script
* Run the scratch script using the `run_command` tool.
* Inspect output logs and adjust selectors if some fields (like amount or category) are missing or misaligned.

---

## Phase 2: Implementation of Scraper Module
### Task 2.1: Write Scraper File
* Create `scrapers/scraper_guptadeepak.py`.
* Copy the parsed mapping logic from the prototype into a public `scrape() -> list[CreditProgram]` function.
* Enclose the scraper loop inside try-except error handling to skip malformed card rows gracefully.
* Return `[]` on fetch failure.

---

## Phase 3: Pipeline Integration
### Task 3.1: Register Scraper in pipeline.py
* Open `pipeline.py`.
* Import the new `scrape` function from `scrapers.scraper_guptadeepak`.
* Append the tuple `("guptadeepak.com", scrape_guptadeepak)` to the `scrapers` list inside `run_pipeline()`.

---

## Phase 4: Final Validation & Cleanup
### Task 4.1: Execute Pipeline Dry Run
* Run `python run.py --dry-run` to verify that the pipeline runs successfully and parses all programs from the new scraper.
* Verify that deduplication is working properly.

### Task 4.2: Scratch File Disposal
* Delete the temporary `test_guptadeepak_temp.py` script from the project root.
