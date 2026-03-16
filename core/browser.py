"""
core/browser.py
===============
Handles opening and closing Chrome browser.
Think of this as: "Turn the car ON and OFF"
You don't need to edit this file.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from utils.logger import setup_logger

log = setup_logger()


def create_browser(headless: bool = False):
    """
    Opens Chrome browser and returns the driver.
    headless=True  → no visible window (background mode)
    headless=False → you can see the browser working
    """
    log.info("Opening Chrome browser...")

    options = Options()

    if headless:
        options.add_argument("--headless=new")

    # These settings make Chrome behave like a real human
    options.add_argument("--window-size=1366,768")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # Pretend to be a real browser (not a bot)
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    # Auto-download the correct ChromeDriver version
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # Hide the fact that we're using automation
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    log.info("Browser ready!")
    return driver


def create_wait(driver, timeout: int = 15):
    """
    Creates a 'waiter' that waits up to timeout seconds
    for elements to appear on the page.
    """
    return WebDriverWait(driver, timeout)
