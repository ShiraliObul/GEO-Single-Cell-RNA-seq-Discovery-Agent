
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project directories
BASE_DIR = Path(__file__).resolve().parent

SKILLS_DIR = BASE_DIR / "skills"

OUTPUT_DIR = BASE_DIR / "output"
# Gemini API configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
NCBI_EMAIL=os.getenv("NCBI_EMAIL")
NCBI_API_KEY = os.getenv("NCBI_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing")

# Validate skills directory
if not SKILLS_DIR.exists():
    raise FileNotFoundError(
        f"Skills directory not found: {SKILLS_DIR}"
    )

