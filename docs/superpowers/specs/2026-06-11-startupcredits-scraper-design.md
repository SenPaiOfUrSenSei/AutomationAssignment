# Design Document: startupcredits.dev Scraper Integration

## 1. Overview
We are adding a new web scraper to aggregate startup credit programs from `https://www.startupcredits.dev/`. 
To ensure maximum accuracy and completeness of the extracted program fields (including validity, eligibility, category, and notes), this scraper will target the central JavaScript dataset located at `https://www.startupcredits.dev/assets/data/credits.js`.

---

## 2. Architecture & Components

### New Scraper: `scrapers/scraper_startupcredits.py`
The new module will expose a single public function `scrape() -> list[CreditProgram]`. It will:
1. **Fetch**: Call `utils.http.fetch` to retrieve `https://www.startupcredits.dev/assets/data/credits.js`.
2. **Convert & Parse**: Use a regex-based helper to transform the JavaScript object array definition (`window.CREDITS_DATA = [...]`) into valid JSON, then parse it using the standard `json` library.
3. **Map**: Convert the parsed dictionaries into `CreditProgram` instances.

### Data Mapping Specifications:
| CreditProgram Field | Source from `credits.js` | Parsing Logic / Heuristics |
| :--- | :--- | :--- |
| **provider** | `provider` | Exact value from JS |
| **program_name** | `name` | Exact value from JS |
| **category** | `category` | Match mapping: `"cloud"` $\rightarrow$ `"☁️ Cloud Infra"`, `"ai"` $\rightarrow$ `"🤖 AI / LLM"`, `"devtools"` $\rightarrow$ `"🛠️ Dev Tools"`. Fallback to `"🛠️ Dev Tools"`. |
| **credit_amount** | `amount` | Exact value from JS |
| **validity** | `expires` | Exact value from JS |
| **eligibility** | `eligibility` | Exact value from JS |
| **requires_vc** | `eligibility` & `summary` | `"Yes"` if keywords like `"vc"`, `"backed"`, `"venture"`, or `"accelerator"` exist in eligibility or summary, else `"No"`. |
| **apply_url** | `link` | Exact value from JS |
| **notes** | `summary` | Exact value from JS |
| **source_site** | Static String | `"startupcredits.dev"` |

---

## 3. Error Handling & Resilience
* **Network Failures**: If HTTP request fails or times out, return an empty list `[]` and log a warning.
* **Syntax/Parse Failures**: If the JavaScript array structure differs from the regex conversion expectations, catch the exception, print an error message, and return `[]`.
* **Individual Card Errors**: Each record mapping is wrapped in a `try-except` block to prevent single record formatting anomalies from failing the entire scraper run.

---

## 4. Pipeline Integration
The scraper will be registered in `pipeline.py` inside the live scraper list:
```python
from scrapers.scraper_startupcredits import scrape as scrape_startupcredits

scrapers = [
    ("creditforstartups.com", scrape_creditforstartups),
    ("trueup.io",             scrape_trueup),
    ("klymentiev.com",        scrape_klymentiev),
    ("startupcredits.dev",    scrape_startupcredits),
]
```

---

## 5. Testing Plan
1. **Scratch Test**: Create a temporary test file `scratch/test_startupcredits.py` inside the artifacts workspace.
2. **Execution**: Run the scratch script to verify fetch, parse conversion, mappings, and validation against `CreditProgram` constraints.
3. **Clean up**: Delete the scratch file after verifying output correctness.
