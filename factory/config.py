"""Shared constants for the click task factory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/pallets/click.git"
BASE_TAG = "8.5.1"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
IMAGE = "click-factory-base:8.5.1"
DRAFTS = ROOT / "drafts"
TASKS = ROOT / "tasks"
EVIDENCE = ROOT / "evidence"
HARBOR = "harbor"  # on PATH, or set HARBOR env var
