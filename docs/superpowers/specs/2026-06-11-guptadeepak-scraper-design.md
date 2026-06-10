# Design Document: guptadeepak.com Scraper Integration

## 1. Overview
We are adding a new web scraper to aggregate startup credit programs from `https://guptadeepak.com/startup-offers/programs`. 
To ensure fast execution and avoid making 70+ requests (which takes over 2 minutes), this scraper will extract program details directly from the 69 card elements rendered on the main programs list page.

---

## 2. Architecture & Components

### New Scraper: `scrapers/scraper_guptadeepak.py`
The new module will expose a single public function `scrape() -> list[CreditProgram]`. It will:
1. **Fetch**: Call `utils.http.fetch` to retrieve `https://guptadeepak.com/startup-offers/programs`.
2. **BeautifulSoup Parsing**: Select all card links matching `a[href^="/startup-offers/programs/"]`.
3. **Map**: Parse out DOM elements for name, provider, amount, notes, and tags, converting them into `CreditProgram` instances.

### Data Mapping Specifications:
| CreditProgram Field | DOM Selector / Parse Logic |
| :--- | :--- |
| **provider** | Text of `.text-ink-500` (e.g., `"Amazon Web Services"`) |
| **program_name** | Text of `h3` (e.g., `"AWS Activate"`) |
| **category** | Map first tag chip (e.g., `"Cloud Infrastructure"` $\rightarrow$ `"☁️ Cloud Infra"`, `"AI Platforms"` $\rightarrow$ `"🤖 AI / LLM"`, `"Developer Tools"` $\rightarrow$ `"🛠️ Dev Tools"`, etc.). Fallback to standard guess category logic. |
| **credit_amount** | Text of the `div` containing card's maximum value (e.g., `"Up to $100,000 ($300,000 for AI)"`) |
| **validity** | Search card notes for keywords (e.g. `"12 months"`, `"2 years"`, `"24 months"`); default to `"12 months"` |
| **eligibility** | Join remaining card chips (e.g., `"Bootstrapped, Pre-seed"`) |
| **requires_vc** | `"Yes"` if any tag chip text contains `"needs referral"`, else `"No"` |
| **apply_url** | Construct full URL: `https://guptadeepak.com` + card `href` |
| **notes** | Text of paragraph element `p` (card description) |
| **source_site** | Static String: `"guptadeepak.com"` |

---

## 3. Error Handling & Resilience
* **Network Failures**: Returns `[]` gracefully and prints warning upon HTTP failures.
* **DOM Selector Failures**: Each card parsing block is enclosed in a `try-except` block. If parsing a specific card raises an exception, it is skipped and logged, and execution continues.

---

## 4. Pipeline Integration
The scraper will be registered in `pipeline.py` inside the live scraper list:
```python
from scrapers.scraper_guptadeepak import scrape as scrape_guptadeepak

scrapers = [
    ("creditforstartups.com", scrape_creditforstartups),
    ("trueup.io",             scrape_trueup),
    ("klymentiev.com",        scrape_klymentiev),
    ("startupcredits.dev",    scrape_startupcredits),
    ("guptadeepak.com",       scrape_guptadeepak),
]
```

---

## 5. Testing Plan
1. **Scratch Test**: Create `test_guptadeepak_temp.py` in the project root to run locally and test card DOM selector accuracy.
2. **Validation**: Execute the script and inspect results.
3. **Disposal**: Delete the scratch file after testing.
