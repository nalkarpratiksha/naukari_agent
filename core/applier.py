"""
core/applier.py
===============
Handles clicking the Apply button on each job.
Think of this as: "The agent finds the Apply button and clicks it for you"
You don't need to edit this file.
"""

from dataclasses import dataclass, field
from datetime import datetime
from selenium.webdriver.common.by import By
from utils.helpers import pause, safe_click, close_popups
from utils.logger import setup_logger

log = setup_logger()


@dataclass
class JobApplication:
    """
    Stores the result of one job application attempt.
    Like a receipt for each job the agent tried to apply to.
    """
    title:     str
    company:   str
    location:  str
    status:    str   # "applied" / "skipped" / "already_applied" / "error"
    url:       str = ""
    note:      str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))


def apply_to_job(driver, card, job_info: dict, skip_keywords: list) -> JobApplication:
    """
    Tries to apply to a single job card.
    Returns a JobApplication object with the result.
    """
    title    = job_info["title"]
    company  = job_info["company"]
    location = job_info["location"]
    url      = job_info["url"]

    log.info(f"  → {title} @ {company}")

    # ── Check 1: Should we skip this job? ─────────────────────────────────────
    if _should_skip(title, skip_keywords):
        log.info("     Skipped (matched skip keyword)")
        return JobApplication(title, company, location, "skipped", url, "keyword filter")

    # ── Check 2: Already applied before? ──────────────────────────────────────
    if _already_applied(card):
        log.info("     Already applied to this job before")
        return JobApplication(title, company, location, "already_applied", url)

    # ── Step 3: Find and click Apply button ───────────────────────────────────
    apply_btn = _find_apply_button(card)

    if not apply_btn and url:
        # Apply button not in card — open the job page
        apply_btn = _open_job_page_and_find_button(driver, url)
        opened_new_tab = True
    else:
        opened_new_tab = False

    if not apply_btn:
        log.warning("     Could not find Apply button")
        _debug_print_all_buttons(driver, card)
        _close_extra_tabs(driver)
        return JobApplication(title, company, location, "error", url, "no apply button found")

    # ── Step 4: Click Apply ────────────────────────────────────────────────────
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", apply_btn)
        pause(1, 2)
        safe_click(driver, apply_btn)
        pause(2, 4)

        # Handle any "Confirm Apply" popup
        _confirm_apply_popup(driver)

        _close_extra_tabs(driver)
        log.info("     ✅ Applied!")
        return JobApplication(title, company, location, "applied", url)

    except Exception as e:
        log.error(f"     ❌ Error clicking apply: {e}")
        _close_extra_tabs(driver)
        return JobApplication(title, company, location, "error", url, str(e))


# ── Private helper functions ──────────────────────────────────────────────────

def _should_skip(title: str, skip_keywords: list) -> bool:
    """Returns True if the job title contains any word from skip_keywords."""
    title_lower = title.lower()
    return any(kw.lower() in title_lower for kw in skip_keywords)


def _already_applied(card) -> bool:
    """Checks if the job card shows 'Already Applied' badge."""
    try:
        badge = card.find_element(By.CSS_SELECTOR, ".applied-job, [class*='alreadyApplied'], [class*='already-applied']")
        return badge.is_displayed()
    except Exception:
        return False


def _find_apply_button(card):
    """
    Looks for Apply button inside a job card.
    Uses 3 strategies — CSS selectors, text match, and XPath.
    """

    # Strategy 1: CSS class/id selectors
    css_selectors = [
        "button.apply-button",
        "button[class*='applyBtn']",
        "button[class*='apply-btn']",
        "button[class*='applyButton']",
        "button[class*='apply_btn']",
        "a[class*='applyBtn']",
        "a[class*='apply-btn']",
        ".apply-btn",
        ".applyBtn",
        "button.btn-dark",
        "button[type='button']",
    ]
    for sel in css_selectors:
        try:
            buttons = card.find_elements(By.CSS_SELECTOR, sel)
            for btn in buttons:
                text = btn.text.strip().lower()
                if text in ("apply", "apply now", "easy apply") and btn.is_displayed():
                    log.debug(f"     Found via CSS: {sel}")
                    return btn
        except Exception:
            continue

    # Strategy 2: Find ALL buttons/links and check their text
    try:
        all_btns = card.find_elements(By.TAG_NAME, "button") + \
                   card.find_elements(By.TAG_NAME, "a")
        for btn in all_btns:
            text = btn.text.strip().lower()
            if text in ("apply", "apply now", "easy apply") and btn.is_displayed():
                log.debug("     Found via text scan")
                return btn
    except Exception:
        pass

    # Strategy 3: XPath — find anything that SAYS "Apply"
    try:
        xpath_btns = card.find_elements(
            By.XPATH,
            ".//button[contains(translate(text(),'APPLY','apply'),'apply')] | "
            ".//a[contains(translate(text(),'APPLY','apply'),'apply')]"
        )
        for btn in xpath_btns:
            if btn.is_displayed():
                log.debug("     Found via XPath")
                return btn
    except Exception:
        pass

    return None


def _open_job_page_and_find_button(driver, url: str):
    """
    Opens the full job detail page in a new tab.
    Uses same 3-strategy approach on the full page.
    """
    try:
        driver.execute_script(f"window.open('{url}', '_blank');")
        driver.switch_to.window(driver.window_handles[-1])
        pause(3, 5)
        close_popups(driver)

        # Strategy 1: Common IDs and classes on job detail page
        css_selectors = [
            "#apply-button",
            "#applyButton",
            ".apply-button",
            ".applyButton",
            "button[id*='apply']",
            "button[class*='apply']",
            "a[id*='apply']",
            "a[class*='apply']",
            "button[class*='Apply']",
            "a[class*='Apply']",
        ]
        for sel in css_selectors:
            try:
                btn = driver.find_element(By.CSS_SELECTOR, sel)
                if btn.is_displayed():
                    log.debug(f"     (job page) Found via CSS: {sel}")
                    return btn
            except Exception:
                continue

        # Strategy 2: Scan all buttons on the page for "Apply" text
        all_btns = driver.find_elements(By.TAG_NAME, "button") + \
                   driver.find_elements(By.TAG_NAME, "a")
        for btn in all_btns:
            text = btn.text.strip().lower()
            if text in ("apply", "apply now", "easy apply") and btn.is_displayed():
                log.debug("     (job page) Found via text scan")
                return btn

        # Strategy 3: XPath on full page
        xpath_btns = driver.find_elements(
            By.XPATH,
            "//button[contains(translate(text(),'APPLY','apply'),'apply')] | "
            "//a[contains(translate(text(),'APPLY','apply'),'apply')]"
        )
        for btn in xpath_btns:
            if btn.is_displayed():
                log.debug("     (job page) Found via XPath")
                return btn

    except Exception as e:
        log.warning(f"     Could not open job page: {e}")

    return None


def _confirm_apply_popup(driver):
    """Clicks 'Confirm' or 'Apply' if a confirmation popup appears."""
    confirm_selectors = [
        ".apply-confirm button",
        "button[class*='confirm']",
        ".modal button[type='submit']",
        ".applyNow",
    ]
    for sel in confirm_selectors:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, sel)
            if btn.is_displayed() and "apply" in btn.text.lower():
                safe_click(driver, btn)
                pause(1, 2)
                return
        except Exception:
            continue


def _close_extra_tabs(driver):
    """If extra browser tabs were opened, close them and go back to main tab."""
    try:
        if len(driver.window_handles) > 1:
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
    except Exception:
        pass


def _debug_print_all_buttons(driver, card):
    """
    DEBUG HELPER — When Apply button is not found, this prints ALL
    buttons and links visible on the page so we can see their real text/class.
    This helps us understand what Naukri is actually showing.
    """
    log.info("     --- DEBUG: Scanning all buttons on page ---")
    try:
        # Scan buttons inside the card first
        btns = card.find_elements(By.TAG_NAME, "button")
        links = card.find_elements(By.TAG_NAME, "a")
        all_els = btns + links
        if all_els:
            log.info(f"     Found {len(all_els)} button/link elements in card:")
            for el in all_els[:10]:   # show max 10
                try:
                    text = el.text.strip()
                    cls  = el.get_attribute("class") or ""
                    eid  = el.get_attribute("id") or ""
                    if text or cls:
                        log.info(f"       TEXT='{text}'  CLASS='{cls[:60]}'  ID='{eid}'")
                except Exception:
                    pass
        else:
            log.info("     No buttons found in card — scanning full page...")
            page_btns = driver.find_elements(By.TAG_NAME, "button")
            for el in page_btns[:10]:
                try:
                    text = el.text.strip()
                    cls  = el.get_attribute("class") or ""
                    if text:
                        log.info(f"       PAGE BUTTON: TEXT='{text}'  CLASS='{cls[:60]}'")
                except Exception:
                    pass
    except Exception as e:
        log.info(f"     Debug scan failed: {e}")
    log.info("     --- END DEBUG ---")