# ⚡ ArisX Startup Credits Scraper

Automated scraper that aggregates **117+ startup credit programs** (AWS, Anthropic, Deepgram, OpenAI, Google Cloud, etc.) and pushes them to a Google Sheet using SQLite as a local source of truth, featuring a weighted priority scoring model, a news feed, a local FastAPI server, and a concurrent scheduler.

---

# 📁 Project Structure

```
arisx-credits-scraper/
├── run.py                          # Entry point (CLI + threaded scheduler + server)
├── pipeline.py                     # Core orchestrator (scrapes -> DB -> Sheets)
├── api.py                          # FastAPI Status & Programs server
├── requirements.txt                # Dependencies (now includes SQLAlchemy, FastAPI, Uvicorn)
├── Dockerfile                      # Builds python runner environment
├── docker-compose.yml              # Runs concurrent --serve, exposes port, and mounts DB
├── .env.example                    # Template environment configs
│
├── scrapers/                       # Scraper Modules
│   ├── scraper_seed.py             # 34 verified baseline programs (fallback)
│   ├── scraper_creditforstartups.py
│   ├── scraper_trueup.py
│   ├── scraper_klymentiev.py
│   ├── scraper_startupcredits.py
│   ├── scraper_guptadeepak.py
│   └── news_fetcher.py             # News API & RSS news aggregator
│
├── sheets/
│   └── sheets_manager.py           # Google Sheets auth, formatting, and batch updates
│
└── utils/
    ├── models.py                   # CreditProgram dataclass and sheets schema
    ├── db.py                       # SQLAlchemy ORM model, engine, session, & upsert CRUD
    ├── http.py                     # Retry policy & rotating User-Agent headers
    ├── notifier.py                 # Optional Slack webhook alerts
    └── email_service.py            # Local Ollama (Gemma) AI email notifier
```

---

# 🛠️ Technologies Used
- Backend & Scheduling: Python, `schedule`
- Database: SQLite & SQLAlchemy (ORM)
- API Server: FastAPI & Uvicorn
- Scraping: BeautifulSoup4, lxml, requests, httpx
- Notifications: Slack Incoming Webhooks, AI-powered SMTP Emails via **Ollama (Gemma)**
- Cloud/Deployment: Docker, Docker Compose

---

# 🚀 Quick Start (5 minutes)

1. Clone and Install

```bash
git clone https://github.com/YOUR_USERNAME/arisx-credits-scraper
cd arisx-credits-scraper
pip install -r requirements.txt
```

2. Set up Google Sheets API

  1. Go to [console.cloud.google.com](https://console.cloud.google.com).
  2. Create a project and enable **Google Sheets API** + **Google Drive API**.
  3. Create a **Service Account** → Download the JSON key file → save it as `credentials.json` in the project root.
  4. Create a new Google Sheet → Copy the Sheet ID from the URL.
  5. Share the sheet with the service account email (found in the JSON file) as **Editor**.

3. Configure Environment (Copy env.example)

```bash
cp .env.example .env
# Edit .env:
# GOOGLE_SERVICE_ACCOUNT_JSON=credentials.json
# GOOGLE_SHEET_ID=your_sheet_id_here
# SQLITE_DB_PATH=credits.db                (optional, local DB file path)
# NEWS_API_KEY=your_key_from_newsapi.org  (optional, free tier)
# SLACK_WEBHOOK_URL=...                   (optional)
```

4. Run Modes

```bash
# Mode A: Run once immediately (writes to SQLite first, then mirrors SQLite to Sheets)
python run.py --now

# Mode B: Run API Server + Scheduler together (concurrency via background thread)
python run.py --serve          # starts server on http://localhost:8000 and runs scheduler
python run.py --serve --port 8080   # starts server on custom port

# Mode C: Running in Dry-Run (skips Sheets & SQLite writes)
python run.py --dry-run
python run.py --json           # returns output as JSON structure in console

# Mode D: Run scheduler only (foreground blocking loop)
python run.py --schedule --interval 24
```

5. Running with Docker Compose (API + Scraper + Persistent Database)

We have updated the Docker Compose file to mount the SQLite database file and expose the port for the API server:
```bash
# Place credentials.json in project root, configure .env
docker compose up -d
```
The scraper runs on a schedule in the background, the SQLite database persists on your host disk as `credits.db`, and you can access the API on `http://localhost:8000`.

---

🎯 Features

# ⚖️ Weighted Priority Score (0-100)
Every program in SQLite and Google Sheets is scored and evaluated using a weighted model:
1. Credit Amount (50% weight): Numerical amount (e.g. `$100k+` gets 100 points, `$5k` gets 40 points).
2. VC Requirement (20% weight): Accessibility (Programs with `"No"` VC requirement get 100 points).
3. Validity (15% weight): Expiration duration (e.g. `>= 2 years` or `"lifetime"` gets 100 points).
4. Eligibility (15% weight): Restrictions (e.g. `"Any registered startup"` gets 100 points).

The score is inserted as the **third column** (between Program Name and Category) on the Google Sheets worksheet.

# 🌐 FastAPI Status & Listing Server
When running the server via `--serve`, you can query:
- `GET /status`: Returns JSON details of the last scraper execution, total records, and details of the last new program:
  ```json
  {
    "last_run": "2026-06-11T12:39:35",
    "total_programs": 117,
    "new_this_run": 2,
    "last_new_program": "Groq Startup Program — $5,000"
  }
  ```
- `GET /programs`: Returns a JSON list of all credit programs in the database, **sorted in descending order by Priority Score** (highest-value, most-accessible programs first).

# 🗄️ Database as Source of Truth
Instead of pushing raw memory scraper results, the scraper pipeline:
1. Performs scraper queries and writes/updates database records in SQLite using SQLAlchemy.
2. Performs case-insensitive uniqueness checks using `dedup_key` (derived from lowercased and stripped `provider` and `program_name`).
3. Queries the complete list of master database records, ordered by priority score.
4. Mirrors this master database list to Google Sheets.

---

# 📊 Google Sheet Columns

The script synchronizes 11 columns in the **Credits Tracker** tab:

1. Provider
2. Program Name
3. Priority Score (NEW)
4. Category
5. Credit Amount
6. Validity
7. Eligibility
8. Requires VC?
9. Apply URL 
10. Notes
11. Source Site

---

# ⚙️ Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_SERVICE_ACCOUNT_JSON` | ✅ Yes | Path to service account JSON key |
| `GOOGLE_SHEET_ID` | ✅ Yes | Google Sheet ID from URL |
| `SQLITE_DB_PATH` | Optional | Local database file name (default: `credits.db`) |
| `OLLAMA_MODEL` | Optional | Local AI email model name (default: `gemma:e4b`) |
| `NEWS_API_KEY` | Optional | Free key from newsapi.org |
| `SLACK_WEBHOOK_URL` | Optional | Slack incoming webhook for notifications |
| `REQUEST_DELAY_SECONDS` | Optional | Delay between HTTP scraping requests (default: 2) |
| `SMTP_HOST` | ✅ Yes | SMTP host URL; i.e. smtp.gmail.com |
| `SMTP_PORT` | ✅ Yes | Port to host the SMTP (587 being the most common and preffered) |
| `SMTP_USER` | ✅ Yes | Your email ID under which you made the app for SMTP |
| `SMTP_PASSWORD` | ✅ Yes | Password from App Passwords in your google account settings... or any other|
| `SMTP_FROM_EMAIL` | ✅ Yes | Email you want to send from |
| `SMTP_TO_EMAIL` | ✅ Yes | Email you want to send to |


# Dedup verification
<img width="925" height="1005" alt="Pasted image (3)" src="https://github.com/user-attachments/assets/73b2643f-5e68-4668-a0e4-ea427846c8e8" />
<img width="935" height="1013" alt="Pasted image (2)" src="https://github.com/user-attachments/assets/2d976523-bd6d-42ac-b496-3d4a8318ef4b" />
<img width="929" height="1000" alt="Pasted image" src="https://github.com/user-attachments/assets/4ab75efb-1ec8-413c-a3b3-5a17cdd08af4" />



