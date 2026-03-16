"""
╔══════════════════════════════════════╗
║      NAUKRI AUTO-APPLY AGENT         ║
║  Run this file to start the agent!   ║
╚══════════════════════════════════════╝

HOW TO RUN:
    python main.py
"""

from core.agent import NaukriAgent
from config.settings import CONFIG
from utils.logger import setup_logger

log = setup_logger()

if __name__ == "__main__":
    log.info("🚀 Starting Naukri Auto-Apply Agent...")

    agent = NaukriAgent(CONFIG)
    agent.run()
