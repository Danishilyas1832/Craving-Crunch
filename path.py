# paths.py
from pathlib import Path
import sys

def app_dir() -> Path:
    # When frozen by PyInstaller, sys.executable is the exe path.
    # When running from source, use project root (this file's parent).
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent

BASE_DIR = app_dir()
ASSETS_DIR = BASE_DIR / "assets"
DB_PATH = BASE_DIR / "craving_crunch.db"
