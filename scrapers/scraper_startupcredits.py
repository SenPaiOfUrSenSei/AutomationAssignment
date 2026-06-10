"""
Scraper: startupcredits.dev
Parses the central JavaScript dataset for maximum fidelity of metadata fields.
"""
import json
import re
from utils.http import fetch
from utils.models import CreditProgram
from rich.console import Console

console = Console()
SOURCE = "startupcredits.dev"
URL = "https://www.startupcredits.dev/assets/data/credits.js"


def scrape() -> list[CreditProgram]:
    console.print(f"[cyan]Scraping {SOURCE}...[/cyan]")
    try:
        js_content = fetch(URL)
        if not js_content:
            console.print(f"[red]Skipping {SOURCE} — fetch failed[/red]")
            return []

        match = re.search(r'window\.CREDITS_DATA\s*=\s*(\[.*?\]);', js_content, re.DOTALL)
        if not match:
            console.print(f"[red]Skipping {SOURCE} — could not find data array[/red]")
            return []

        js_array = match.group(1)

        # 1. Quote keys: replace '  key:' or '\n  key:' with '  "key":'
        json_str = re.sub(r'(\n\s*|\{\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', js_array)

        # 2. Strip trailing commas
        json_str = re.sub(r',\s*([\]\}])', r'\1', json_str)

        try:
            data = json.loads(json_str)
        except Exception as e:
            console.print(f"[red]Skipping {SOURCE} — JSON parsing failed: {e}[/red]")
            return []

        category_map = {
            "cloud": "☁️ Cloud Infra",
            "ai": "🤖 AI / LLM",
            "devtools": "🛠️ Dev Tools"
        }

        programs = []
        for item in data:
            try:
                name = item.get("name", "")
                provider = item.get("provider", "")
                category_raw = item.get("category", "")
                amount = item.get("amount", "")
                expires = item.get("expires", "")
                eligibility = item.get("eligibility", "")
                link = item.get("link", "")
                summary = item.get("summary", "")

                if not name or not provider:
                    continue

                context = (eligibility + " " + summary).lower()
                requires_vc = "Yes" if any(k in context for k in ["vc", "backed", "venture", "accelerator"]) else "No"

                program = CreditProgram(
                    provider=provider,
                    program_name=name,
                    category=category_map.get(category_raw, "🛠️ Dev Tools"),
                    credit_amount=amount,
                    validity=expires if expires else "12 months",
                    eligibility=eligibility if eligibility else "Early-stage startup",
                    requires_vc=requires_vc,
                    apply_url=link if link else URL,
                    notes=summary,
                    source_site=SOURCE
                )
                programs.append(program)
            except Exception as item_error:
                console.print(f"[yellow]Skipping item in {SOURCE} due to mapping error: {item_error}[/yellow]")
                continue

        console.print(f"[green]✓ {SOURCE}: {len(programs)} programs found[/green]")
        return programs

    except Exception as e:
        console.print(f"[red]Error during scraping of {SOURCE}: {e}[/red]")
        return []
