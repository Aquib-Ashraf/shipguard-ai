
import sqlite3

from contextlib import contextmanager
from pathlib import Path

from app.core.storage_config import DATABASE_PATH


@contextmanager
def database_connection(
    path: Path = DATABASE_PATH,
):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700,
    )

    connection = sqlite3.connect(
        str(path),
        timeout=5,
    )

    connection.row_factory = sqlite3.Row

    try:

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def initialize_database(
    path: Path = DATABASE_PATH,
):

    with database_connection(path) as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS scans (
                scan_id TEXT PRIMARY KEY,

                parent_scan_id TEXT,

                scan_type TEXT NOT NULL
                    CHECK (
                        scan_type IN (
                            'initial',
                            'regression'
                        )
                    ),

                target_url TEXT NOT NULL,

                created_at TEXT NOT NULL,

                ai_model TEXT,

                requirements TEXT,

                plan_json TEXT NOT NULL,

                plan_hash TEXT NOT NULL,

                execution_json TEXT NOT NULL,

                report_json TEXT NOT NULL,

                total_tests INTEGER NOT NULL,

                passed_tests INTEGER NOT NULL,

                failed_tests INTEGER NOT NULL,

                duration_ms INTEGER NOT NULL,

                FOREIGN KEY (parent_scan_id)
                    REFERENCES scans(scan_id)
            )
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
                idx_scans_created_at
            ON scans(created_at DESC)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
                idx_scans_parent
            ON scans(parent_scan_id)
            """
        )
