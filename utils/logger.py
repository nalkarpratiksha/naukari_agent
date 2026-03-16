"""
utils/logger.py
===============
Sets up logging so you can see what the agent is doing in real-time.
Think of this as: "The agent's diary — it writes down everything it does"
You don't need to edit this file.
"""

import logging
import os
from datetime import datetime


def setup_logger(name: str = "NaukriAgent") -> logging.Logger:
    """
    Creates a logger that:
    - Prints messages to your terminal (so you can watch live)
    - Saves messages to a log file in the logs/ folder
    """
    logger = logging.getLogger(name)

    # Don't add duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # Format: "10:30:45  INFO      Found 15 jobs on this page"
    formatter = logging.Formatter(
        fmt="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%H:%M:%S"
    )

    # ── Handler 1: Print to terminal ──────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ── Handler 2: Save to log file ───────────────────────────────────────────
    os.makedirs("logs", exist_ok=True)   # Create logs/ folder if it doesn't exist
    log_filename = f"logs/session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_filename, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
