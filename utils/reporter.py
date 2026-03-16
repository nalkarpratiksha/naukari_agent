"""
utils/reporter.py
=================
Shows a summary at the end and saves results to a CSV file.
Think of this as: "The agent's final report card after it finishes working"
You don't need to edit this file.
"""

import os
from datetime import datetime
from utils.logger import setup_logger

log = setup_logger()


def print_summary(applications: list):
    """
    Prints a nice summary of what the agent did this session.
    Shows how many jobs were applied, skipped, already applied, or had errors.
    """
    counts = {}
    for app in applications:
        counts[app.status] = counts.get(app.status, 0) + 1

    log.info("")
    log.info("╔══════════════════════════════════════════╗")
    log.info("║           SESSION SUMMARY                ║")
    log.info("╠══════════════════════════════════════════╣")
    log.info(f"║  Total processed  : {len(applications):<22}║")
    log.info(f"║  ✅ Applied        : {counts.get('applied', 0):<22}║")
    log.info(f"║  ⏭️  Already applied: {counts.get('already_applied', 0):<22}║")
    log.info(f"║  ⏩ Skipped        : {counts.get('skipped', 0):<22}║")
    log.info(f"║  ❌ Errors         : {counts.get('error', 0):<22}║")
    log.info("╚══════════════════════════════════════════╝")

    if applications:
        applied_jobs = [a for a in applications if a.status == "applied"]
        if applied_jobs:
            log.info("\n  Jobs you applied to this session:")
            for a in applied_jobs:
                log.info(f"    ✅ {a.title} @ {a.company} ({a.location})")


def save_csv_report(applications: list):
    """
    Saves all application results to a CSV file in the data/ folder.
    You can open this file in Excel or Google Sheets.
    """
    if not applications:
        return

    os.makedirs("data", exist_ok=True)
    filename = f"data/applications_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"

    with open(filename, "w", encoding="utf-8") as f:
        # Header row
        f.write("Time,Title,Company,Location,Status,Note,URL\n")

        # One row per application
        for a in applications:
            # Escape commas in fields
            title    = a.title.replace(",", " ")
            company  = a.company.replace(",", " ")
            location = a.location.replace(",", " ")
            note     = a.note.replace(",", " ")

            f.write(f"{a.timestamp},{title},{company},{location},{a.status},{note},{a.url}\n")

    log.info(f"\n  📄 Report saved to: {filename}")
    log.info(f"     Open it in Excel or Google Sheets to track your applications!")
