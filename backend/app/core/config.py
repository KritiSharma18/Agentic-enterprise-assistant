import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
DEFAULT_PDF_NAME = "itc_annual_report_2025.pdf"
