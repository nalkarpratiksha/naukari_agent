"""
core/agent.py
=============
The BRAIN of the agent. It brings everything together:
  1. Opens browser
  2. Logs in
  3. Searches jobs
  4. Applies to each job
  5. Shows summary and saves CSV

Think of this as: "The manager who tells everyone what to do"
You don't need to edit this file.
"""

from core.browser  import create_browser, create_wait
from core.login    import login
from core.searcher import build_search_url, get_job_cards, go_to_next_page, extract_job_info
from core.applier  import apply_to_job, JobApplication
from utils.helpers import pause, close_popups
from utils.reporter import print_summary, save_csv_report
from utils.logger  import setup_logger

log = setup_logger()


class NaukriAgent:
    """
    The main agent class.
    Creates one instance and calls .run() to start everything.
    """

    def __init__(self, config: dict):
        self.cfg     = config
        self.driver  = None
        self.wait    = None
        self.applied = []   # List of JobApplication results

    def run(self):
        """
        Main entry point — runs the full apply workflow.
        Called from main.py.
        """
        try:
            # ── Step 1: Open browser ──────────────────────────────────────────
            self.driver = create_browser(headless=self.cfg["headless"])
            self.wait   = create_wait(self.driver)

            # ── Step 2: Log in ────────────────────────────────────────────────
            success = login(self.driver, self.cfg["email"], self.cfg["password"])
            if not success:
                log.error("Aborting — could not log in. Check your credentials.")
                return

            close_popups(self.driver)

            # ── Step 3: Loop over each job title ──────────────────────────────
            total_applied = 0

            for job_title in self.cfg["job_titles"]:

                if total_applied >= self.cfg["max_applications"]:
                    log.info(f"Reached max applications limit ({self.cfg['max_applications']}). Stopping.")
                    break

                log.info("")
                log.info("=" * 55)
                log.info(f"  Searching: {job_title} in {self.cfg['location']}")
                log.info("=" * 55)

                # Go to the search results page
                url = build_search_url(
                    job_title    = job_title,
                    location     = self.cfg["location"],
                    experience   = self.cfg["experience"],
                    freshness    = self.cfg.get("freshness"),
                )
                self.driver.get(url)
                pause(3, 5)
                close_popups(self.driver)

                # ── Step 4: Go through pages of results ───────────────────────
                page = 1
                while total_applied < self.cfg["max_applications"]:
                    log.info(f"\n  Page {page}:")

                    cards = get_job_cards(self.driver)
                    if not cards:
                        log.info("  No more jobs found. Moving to next search.")
                        break

                    # ── Step 5: Apply to each job on the page ─────────────────
                    for card in cards:
                        if total_applied >= self.cfg["max_applications"]:
                            break

                        job_info = extract_job_info(card)

                        result = apply_to_job(
                            driver        = self.driver,
                            card          = card,
                            job_info      = job_info,
                            skip_keywords = self.cfg["skip_keywords"],
                        )

                        self.applied.append(result)

                        if result.status == "applied":
                            total_applied += 1
                            log.info(f"     Progress: {total_applied}/{self.cfg['max_applications']} applied")

                        # Wait between each job (be human-like!)
                        pause(self.cfg["min_delay"], self.cfg["max_delay"])

                    # ── Step 6: Go to next page ───────────────────────────────
                    if go_to_next_page(self.driver):
                        page += 1
                    else:
                        log.info("  No more pages for this search.")
                        break

        except KeyboardInterrupt:
            log.info("\n⚠️  Agent stopped by user (Ctrl+C)")

        except Exception as e:
            log.error(f"Unexpected error: {e}")

        finally:
            # ── Always run these at the end ───────────────────────────────────
            print_summary(self.applied)
            save_csv_report(self.applied)

            if self.driver:
                self.driver.quit()
                log.info("Browser closed.")
