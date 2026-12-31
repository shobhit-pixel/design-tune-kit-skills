"""Locate packaged or checked-in data."""
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ROOT = REPO_ROOT if (REPO_ROOT/"knowledge").is_dir() else Path(__file__).resolve().parent/"_data"

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))
