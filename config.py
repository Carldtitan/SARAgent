"""LabPilot — central config (model name, paths, pricing)."""
from pathlib import Path

ROOT = Path(__file__).parent
SKILLS_DIR = ROOT / "skills"
INPUTS_DIR = ROOT / "inputs"
OUTPUTS_DIR = ROOT / "outputs"

# The hackathon prompt asks for Gemini 3.5 Flash; on personal accounts that
# model id may 404 until your hackathon credits are provisioned. Swap when
# the hackathon account is live.
MODEL = "gemini-2.5-flash"
# MODEL = "gemini-3.5-flash"

# Lab pricing (real US RF labs are roughly $200–$450/hr loaded).
LAB_RATE_USD_PER_HOUR = 300.0
ROBOT_RATE_USD_PER_HOUR = 250.0
ADMIN_FEE_USD = 1500.0
