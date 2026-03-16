"""
core/searcher.py
================
Handles searching for jobs on Naukri.
Think of this as: "The agent types the job name in search bar and hits Enter"
You don't need to edit this file.
"""

from selenium.webdriver.common.by import By
from utils.helpers import pause, safe_click, close_popups
from utils.logger import setup_logger

log = setup_logger()

NAUKRI_BASE = "https://www.naukri.com"


def build_search_url(job_title: str, location: str, experience: str, freshness: str = None) -> str:
    """
    Builds a Naukri search URL.

    Example output:
    https://www.naukri.com/software-engineer-jobs-in-pune-3?jobAge=7
    """
    # Convert spaces to hyphens: "Software Engineer" → "software-engineer"
    title_slug = job_title.lower().strip().replace(" ", "-")
    loc_slug   = location.lower().strip().replace(" ", "-")

    url = f"{NAUKRI_BASE}/{title_slug}-jobs-in-{loc_slug}-{experience}"

    if freshness:
        url += f"?jobAge={freshness}"

    log.info(f"Search URL: {url}")
    return url


def get_job_cards(driver) -> list:
    """
    Finds all job listings on the current page.
    Returns a list of job card elements.
    """
    # Naukri uses different CSS classes sometimes, so we try multiple
    selectors = [
        "article.jobTuple",
        "[class*='srp-jobtuple']",
        ".jobTupleHeader",
        ".job-tuple",
        "[class*='jobTuple']",
    ]

    for sel in selectors:
        try:
            cards = driver.find_elements(By.CSS_SELECTOR, sel)
            if cards:
                log.info(f"   Found {len(cards)} jobs on this page")
                return cards
        except Exception:
            continue

    log.warning("   No job cards found on this page")
    return []


def go_to_next_page(driver) -> bool:
    """
    Clicks the 'Next' button to go to the next page of results.
    Returns True if successful, False if there's no next page.
    """
    next_selectors = [
        "a[class*='next']",
        ".nextBtn",
        "a[title='Next']",
        "[class*='pagination'] a:last-child",
    ]

    for sel in next_selectors:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, sel)
            if btn.is_displayed() and btn.is_enabled():
                safe_click(driver, btn)
                pause(3, 5)
                close_popups(driver)
                return True
        except Exception:
            continue

    return False  # No next page found


def extract_job_info(card) -> dict:
    """
    Reads the job title, company name, location and URL from a job card.
    Returns a dictionary with all the info.
    """
    info = {
        "title":   "Unknown Title",
        "company": "Unknown Company",
        "location": "Unknown Location",
        "url": "",
    }

    # Try to get job title
    for sel in [".title", ".jobTitle", "a.title", "[class*='jobTitle']"]:
        try:
            info["title"] = card.find_element(By.CSS_SELECTOR, sel).text.strip()
            break
        except Exception:
            continue

    # Try to get company name
    for sel in [".companyInfo a", ".comp-name", "[class*='companyName']", ".company-name"]:
        try:
            info["company"] = card.find_element(By.CSS_SELECTOR, sel).text.strip()
            break
        except Exception:
            continue

    # Try to get location
    for sel in [".location", ".locWdth", "[class*='location']"]:
        try:
            info["location"] = card.find_element(By.CSS_SELECTOR, sel).text.strip()
            break
        except Exception:
            continue

    # Try to get the job page URL
    for sel in ["a.title", "a[title]", ".jobTupleHeader a"]:
        try:
            link = card.find_element(By.CSS_SELECTOR, sel)
            info["url"] = link.get_attribute("href") or ""
            break
        except Exception:
            continue

    return info
