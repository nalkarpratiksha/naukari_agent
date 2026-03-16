"""
config/settings.py
==================
THIS IS THE ONLY FILE YOU NEED TO EDIT!
Change the values below to match your profile and job preferences.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # Reads your .env file automatically

CONFIG = {

    # ─────────────────────────────────────────
    # 1. YOUR LOGIN CREDENTIALS
    #    Put these in .env file (safer) OR type directly here
    # ─────────────────────────────────────────
    "email":    os.getenv("NAUKRI_EMAIL", "your@email.com"),
    "password": os.getenv("NAUKRI_PASSWORD", "yourpassword"),


    # ─────────────────────────────────────────
    # 2. WHAT JOBS DO YOU WANT TO APPLY FOR?
    #    Add as many job titles as you want
    # ─────────────────────────────────────────
    "job_titles": [
        "AI Engineer",
        "Machine Learning Engineer",
        "Data Scientist",
        "Generative AI Engineer",
        "NLP Engineer",
        "Data Analyst",
        "AI/ML Engineer"
    ],


    # ─────────────────────────────────────────
    # 3. WHERE DO YOU WANT TO WORK?
    # ─────────────────────────────────────────
    "location": "Pune",           # Your preferred city


    # ─────────────────────────────────────────
    # 4. YOUR EXPERIENCE
    # ─────────────────────────────────────────
    "experience": "0",            # Number of years (as a string)


    # ─────────────────────────────────────────
    # 5. HOW MANY JOBS TO APPLY PER RUN?
    #    Keep it under 50 to avoid Naukri banning you
    # ─────────────────────────────────────────
    "max_applications": 20,


    # ─────────────────────────────────────────
    # 6. HOW FRESH SHOULD JOBS BE?
    #    "10" = posted today, "15" = last week, "10" = last month
    # ─────────────────────────────────────────
    "freshness": "10",


    # ─────────────────────────────────────────
    # 7. JOBS TO SKIP
    #    If job title contains any of these words, it will be skipped
    # ─────────────────────────────────────────
    "skip_keywords": [
        "unpaid",
        "SOFTWARE DEVELOPER",
    ],


    # ─────────────────────────────────────────
    # 8. SPEED SETTINGS
    #    Random delays between actions (acts like a human)
    #    Don't make these too short or Naukri will block you!
    # ─────────────────────────────────────────
    "min_delay": 3,               # Minimum seconds to wait between actions
    "max_delay": 7,               # Maximum seconds to wait between actions


    # ─────────────────────────────────────────
    # 9. BROWSER SETTINGS
    #    headless = True  → runs in background (no browser window)
    #    headless = False → you can WATCH it apply (recommended first time)
    # ─────────────────────────────────────────
    "headless": False,
}
