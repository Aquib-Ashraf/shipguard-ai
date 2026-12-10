import os

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

STORAGE_DIR = Path(
    os.environ.get(
        "SHIPGUARD_STORAGE_DIR",
        str(BASE_DIR / "storage"),
    )
)

DATABASE_PATH = STORAGE_DIR / "shipguard.sqlite3"

MAX_HISTORY_LIMIT = 100

DEFAULT_HISTORY_LIMIT = 30

MAX_REPORT_BYTES = 5_000_000

MAX_STORED_REPORTS = 200
