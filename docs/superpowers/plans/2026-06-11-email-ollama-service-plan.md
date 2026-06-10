# Implementation Plan: SMTP Email and Ollama Notification Service

This document outlines the step-by-step implementation tasks required to add the new email alert service.

---

## Phase 1: Environment Setup
### Task 1.1: Edit .env.example
* Add SMTP variables (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_TO_EMAIL`) and `OLLAMA_MODEL` to `.env.example`.

---

## Phase 2: Create Email Service Module
### Task 2.1: Write utils/email_service.py
* Implement `send_new_programs_alert(new_programs: list[CreditProgram])`.
* Try connecting to Ollama. If it fails, log the background startup instructions (`ollama serve`) and use the static template fallback.
* If Ollama is reachable, check/pull `OLLAMA_MODEL` (defaulting to `gemma:e4b`).
* Build a detailed prompt of new programs, run text generation, and retrieve the email content.
* Establish an SMTP STARTTLS connection (port 587) with credentials, build `MIMEMultipart`, and send the mail to `SMTP_TO_EMAIL`.

---

## Phase 3: Sheets Manager Integration
### Task 3.1: Update sheets/sheets_manager.py
* Modify `push_programs()` to compile the list of newly appended programs.
* At the end of `push_programs()`, invoke `send_new_programs_alert()` inside a try-except block to make the pipeline resilient.

---

## Phase 4: local Testing & Validation (Waiting for user env input)
### Task 4.1: Ask User to configure .env
* Proactively ask the user to fill in the SMTP variables and their recipient address in `.env`.
* Pause and wait for user confirmation.

### Task 4.2: Create and Execute Scratch Test Script
* Create `test_email_temp.py` to trigger a simulated discovery of a fake credit program.
* Run the test script to verify email generation (Ollama) and delivery (SMTP).
* Delete the temporary script `test_email_temp.py`.
