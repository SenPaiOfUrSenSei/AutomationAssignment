"""
Scraper: guptadeepak.com/startup-offers/programs
Parses card-based layout to extract 69 startup credit programs.
"""
import re
from bs4 import BeautifulSoup
from utils.http import fetch
from utils.models import CreditProgram
from rich.console import Console

console = Console()
SOURCE = "guptadeepak.com"
URL = "https://guptadeepak.com/startup-offers/programs"


def scrape() -> list[CreditProgram]:
    console.print(f"[cyan]Scraping {SOURCE}...[/cyan]")
    try:
        html = fetch(URL)
        if not html:
            console.print(f"[red]Skipping {SOURCE} — fetch failed[/red]")
            return []

        soup = BeautifulSoup(html, "lxml")
        cards = soup.find_all("a", href=lambda href: href and href.startswith("/startup-offers/programs/"))
        if not cards:
            console.print(f"[red]Skipping {SOURCE} — no programs found on page[/red]")
            return []

        category_map = {
            "Cloud Infrastructure": "☁️ Cloud Infra",
            "AI Platforms": "🤖 AI / LLM",
            "Developer Tools": "🛠️ Dev Tools",
            "Customer Support": "🛠️ Dev Tools",
            "Fintech & Banking": "🏦 Fintech / Misc",
            "Incorporation & Legal": "🏦 Fintech / Misc",
            "HR & Payroll": "🏦 Fintech / Misc",
            "CRM & Sales": "📈 CRM / Growth",
            "Marketing & GEO": "📈 CRM / Growth",
            "Marketing": "📈 CRM / Growth",
            "Productivity": "🛠️ Dev Tools",
            "Design": "🛠️ Dev Tools",
            "Security & Compliance": "🛠️ Dev Tools",
            "Auth & Identity": "🛠️ Dev Tools",
            "Database": "🛠️ Dev Tools",
            "Analytics & Data": "🛠️ Dev Tools",
        }

        programs = []
        for card in cards:
            try:
                provider_el = card.find("div", class_="text-ink-500")
                provider = provider_el.get_text(strip=True) if provider_el else "Unknown"

                name_el = card.find("h3")
                name = name_el.get_text(strip=True) if name_el else "Unknown"

                amount_el = card.find("div", class_="text-base")
                amount = amount_el.get_text(strip=True) if amount_el else "Varies"

                notes_el = card.find("p")
                notes = notes_el.get_text(strip=True) if notes_el else ""

                tags_container = card.find("div", class_="flex-wrap")
                chips = [span.get_text(strip=True) for span in tags_container.find_all("span")] if tags_container else []

                category_raw = chips[0] if chips else ""
                category = category_map.get(category_raw, "🛠️ Dev Tools")

                eligibility = ", ".join(chips[1:]) if len(chips) > 1 else "Early-stage startup"

                requires_vc = "Yes" if any("referral" in chip.lower() and "needs" in chip.lower() for chip in chips) else "No"

                # Guess validity from notes
                validity = "12 months"
                match_valid = re.search(r'(\d+\s*(?:month|year)s?)', notes, re.IGNORECASE)
                if match_valid:
                    validity = match_valid.group(1)

                apply_url = f"https://guptadeepak.com{card['href']}"

                program = CreditProgram(
                    provider=provider,
                    program_name=name,
                    category=category,
                    credit_amount=amount,
                    validity=validity,
                    eligibility=eligibility,
                    requires_vc=requires_vc,
                    apply_url=apply_url,
                    notes=notes,
                    source_site=SOURCE
                )
                programs.append(program)
            except Exception as item_error:
                console.print(f"[yellow]Skipping card in {SOURCE} due to mapping error: {item_error}[/yellow]")
                continue

        console.print(f"[green]✓ {SOURCE}: {len(programs)} programs found[/green]")
        return programs

    except Exception as e:
        console.print(f"[red]Error during scraping of {SOURCE}: {e}[/red]")
        return []
