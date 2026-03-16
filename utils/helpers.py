"""
utils/helpers.py
================
Small reusable helper functions used across the whole project.
Think of this as: "A toolbox of tiny tools"
You don't need to edit this file.
"""

import time
import random
from selenium.webdriver.common.by import By
from selenium.common.exceptions import ElementClickInterceptedException


def pause(min_seconds: float = 2, max_seconds: float = 5):
    """
    Waits a random amount of time between min and max seconds.
    This makes the agent behave like a human (not a robot).

    Example: pause(2, 5) waits between 2 to 5 seconds randomly
    """
    duration = random.uniform(min_seconds, max_seconds)
    time.sleep(duration)


def safe_click(driver, element):
    """
    Clicks an element. If normal click fails, uses JavaScript to force click.
    Think of this as: "Click the button, and if it's blocked, force-click it"
    """
    try:
        element.click()
    except ElementClickInterceptedException:
        # Something is covering the button — use JavaScript to click instead
        driver.execute_script("arguments[0].click();", element)
    except Exception:
        driver.execute_script("arguments[0].click();", element)


def close_popups(driver):
    """
    Tries to close any popups or overlays that Naukri shows.
    These can block the Apply button if not closed.
    """
    popup_close_selectors = [
        "button[data-ga-track='loginClose']",
        ".crossIcon",
        ".close-btn",
        "button.close",
        "[class*='closeModal']",
        "[aria-label='Close']",
    ]

    for sel in popup_close_selectors:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, sel)
            if btn.is_displayed():
                safe_click(driver, btn)
                pause(0.5, 1)
        except Exception:
            continue  # This popup doesn't exist — move on
