"""
core/login.py
=============
Handles logging into Naukri.com.
Think of this as: "Someone types your username and password for you"
You don't need to edit this file.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from utils.helpers import pause, safe_click
from utils.logger import setup_logger

log = setup_logger()

LOGIN_URL = "https://www.naukri.com/nlogin/login"


def login(driver, email: str, password: str) -> bool:
    """
    Opens Naukri login page and signs in with your credentials.
    Returns True if login worked, False if it failed.
    """
    log.info("Going to Naukri login page...")
    driver.get(LOGIN_URL)
    pause(2, 4)

    # ── Step 1: Find the email box ────────────────────────────────────────────
    email_field = _find_email_field(driver)
    if not email_field:
        log.error("❌ Could not find the email box on Naukri login page!")
        log.error("   Naukri may have changed their website design.")
        return False

    email_field.clear()
    email_field.send_keys(email)
    pause(0.5, 1)
    log.info("   Typed email ✓")

    # ── Step 2: Find the password box ─────────────────────────────────────────
    try:
        pwd_field = driver.find_element(By.CSS_SELECTOR, "input[type='password']")
    except Exception:
        log.error("❌ Could not find the password box!")
        return False

    pwd_field.clear()
    pwd_field.send_keys(password)
    pause(0.5, 1)
    log.info("   Typed password ✓")

    # ── Step 3: Click the Login button ────────────────────────────────────────
    try:
        login_btn = driver.find_element(
            By.XPATH,
            "//button[contains(text(),'Login') or contains(text(),'login') or contains(text(),'Sign in')]"
        )
        safe_click(driver, login_btn)
    except Exception:
        # Fallback: press Enter key
        pwd_field.send_keys(Keys.RETURN)

    pause(4, 6)

    # ── Step 4: Check if login actually worked ────────────────────────────────
    if "nlogin" not in driver.current_url:
        log.info("✅ Logged in successfully!")
        return True
    else:
        log.error("❌ Login failed!")
        log.error("   Please check your email and password in config/settings.py")
        log.error(f"   Current URL: {driver.current_url}")
        return False


def _find_email_field(driver):
    """Try multiple ways to find the email input box."""
    selectors = [
        "input[placeholder*='Email']",
        "input[placeholder*='email']",
        "input[type='email']",
        "input[id*='username']",
        "input[name='username']",
    ]
    for sel in selectors:
        try:
            field = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, sel))
            )
            if field:
                return field
        except Exception:
            continue
    return None
