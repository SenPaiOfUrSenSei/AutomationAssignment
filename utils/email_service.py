"""
Email alert service.
Generates email body using local Ollama model (gemma:e4b) and sends it using smtplib (STARTTLS).
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from rich.console import Console
from utils.models import CreditProgram

console = Console()


def _generate_email_content_via_ollama(new_programs: list[CreditProgram], model_name: str) -> str:
    """Uses Ollama library to construct email content using gemma:e4b."""
    import ollama

    details_list = []
    for p in new_programs:
        details_list.append(
            f"Provider: {p.provider}\n"
            f"Program Name: {p.program_name}\n"
            f"Category: {p.category}\n"
            f"Amount: {p.credit_amount}\n"
            f"Validity: {p.validity}\n"
            f"Eligibility: {p.eligibility}\n"
            f"Requires VC: {p.requires_vc}\n"
            f"Apply URL: {p.apply_url}\n"
            f"Notes/Description: {p.notes}\n"
            f"----------------------------------------"
        )
    formatted_programs = "\n".join(details_list)

    prompt = (
        f"Write a professional, concise, and structured email to notify a startup founder about "
        f"{len(new_programs)} new startup credit programs discovered by our crawler.\n\n"
        f"Here are the program details:\n"
        f"{formatted_programs}\n\n"
        f"For each program, you must write:\n"
        f"1. A brief overview of what the program is and why it's highly useful for a startup.\n"
        f"2. Why the startup should apply immediately.\n"
        f"3. A summary of the key details (Amount, Validity, Eligibility, Category, and the Direct Link).\n\n"
        f"Formatting guidelines:\n"
        f"- Output only the final email text (starting with 'Subject: New Startup Credit Programs Discovered' or similar, followed by Salutation, Body, and Sign-off).\n"
        f"- Do not include markdown code block syntax (like ```html or ```text) around the email.\n"
    )

    try:
        # Check connection by listing models
        models = ollama.list()
        
        # Check if configured model exists
        model_exists = any(
            m.get('model') == model_name or m.get('model', '').startswith(model_name)
            for m in models.get('models', [])
        )
        if not model_exists:
            console.print(f"[yellow]Ollama: Model '{model_name}' not found locally. Pulling it now...[/yellow]")
            ollama.pull(model_name)
            console.print(f"[green]✓ Ollama: Model '{model_name}' pulled successfully.[/green]")

        console.print(f"[cyan]Ollama: Generating email content using '{model_name}'...[/cyan]")
        response = ollama.generate(model=model_name, prompt=prompt)
        return response.get('response', '')

    except Exception as e:
        console.print(
            f"[bold red]Ollama connection failed: {e}\n"
            f"Please ensure the local Ollama service is running in the background (e.g., run 'ollama serve' in a separate terminal) and that the model is loaded.[/bold red]"
        )
        raise e


def send_new_programs_alert(new_programs: list[CreditProgram]):
    """Generates and sends an email alert containing the new programs."""
    if not new_programs:
        return

    model_name = os.getenv("OLLAMA_MODEL", "gemma:e4b")
    email_body = ""

    try:
        email_body = _generate_email_content_via_ollama(new_programs, model_name)
    except Exception:
        console.print("[yellow]Ollama generation failed — using static email fallback template[/yellow]")
        fallback_lines = []
        for p in new_programs:
            fallback_lines.append(
                f"• {p.provider} — {p.program_name}\n"
                f"  Category: {p.category}\n"
                f"  Amount: {p.credit_amount}\n"
                f"  Validity: {p.validity}\n"
                f"  Eligibility: {p.eligibility}\n"
                f"  Requires VC: {p.requires_vc}\n"
                f"  Apply URL: {p.apply_url}\n"
                f"  Notes: {p.notes}\n"
            )
        email_body = (
            "Subject: [Static Fallback] New Startup Credit Programs Discovered\n\n"
            "Hello,\n\n"
            f"The scraper has discovered {len(new_programs)} new startup credit programs:\n\n"
            + "\n".join(fallback_lines) +
            "\n\nBest regards,\nArisX Credits Tracker"
        )

    # SMTP Configuration
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    from_email = os.getenv("SMTP_FROM_EMAIL")
    to_email = os.getenv("SMTP_TO_EMAIL")

    if not all([smtp_host, smtp_port, smtp_user, smtp_password, from_email, to_email]):
        console.print("[yellow]SMTP environment variables not fully set. Skipping email send.[/yellow]")
        console.print(f"--- Generated Email Content ---\n{email_body}\n--------------------------------")
        return

    # Composing Email
    try:
        msg = MIMEMultipart()
        msg['From'] = from_email
        msg['To'] = to_email

        subject = f"New Startup Credit Programs Discovered ({len(new_programs)})"
        lines = email_body.strip().split('\n')
        body_start = 0
        if lines and lines[0].lower().startswith("subject:"):
            subject = lines[0].split(":", 1)[1].strip()
            body_start = 1
            if len(lines) > 1 and not lines[1].strip():
                body_start = 2

        msg['Subject'] = subject
        clean_body = "\n".join(lines[body_start:])

        msg.attach(MIMEText(clean_body, 'plain', 'utf-8'))

        console.print(f"[cyan]Connecting to SMTP server {smtp_host}:{smtp_port}...[/cyan]")
        server = smtplib.SMTP(smtp_host, int(smtp_port))
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        console.print("[bold green]✓ Email alert notification sent successfully![/bold green]")

    except Exception as smtp_err:
        console.print(f"[bold red]SMTP delivery failed: {smtp_err}[/bold red]")
