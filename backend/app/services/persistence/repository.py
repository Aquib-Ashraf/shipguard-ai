
import hashlib
import json

from datetime import datetime, timezone
from pathlib import Path

from app.core.storage_config import (
    DATABASE_PATH,
    MAX_HISTORY_LIMIT,
    DEFAULT_HISTORY_LIMIT,
    MAX_REPORT_BYTES,
    MAX_STORED_REPORTS,
)

from app.schemas.test_plan import TestPlan

from app.schemas.test_execution import (
    ExecuteTestsResponse,
)

from app.services.persistence.database import (
    database_connection,
    initialize_database,
)

from app.core.privacy import contains_detectable_secret


def serialize_json(data) -> str:

    return json.dumps(
        data,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )


def calculate_plan_hash(plan: TestPlan) -> str:

    content = serialize_json(
        plan.model_dump(mode="json")
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


class ScanRepository:

    def __init__(
        self,
        path: Path = DATABASE_PATH,
    ):

        self.path = path

    def initialize(self):

        initialize_database(self.path)

    def save(
        self,
        *,
        scan_id: str,
        target_url: str,
        requirements: str | None,
        ai_model: str | None,
        plan: TestPlan,
        execution: ExecuteTestsResponse,
        report: dict,
        duration_ms: int,
        parent_scan_id: str | None = None,
    ) -> dict:


        if contains_detectable_secret({
            "requirements": requirements,
            "plan": plan.model_dump(mode="json"),
            "execution": execution.model_dump(mode="json"),
            "report": report,
        }):
            raise ValueError(
                "Report contains detectable sensitive data."
            )

        plan = TestPlan.model_validate(
            plan.model_dump()
        )

        if execution.plan_id != plan.plan_id:
            raise ValueError("Plan ID mismatch.")

        if execution.target_url != target_url:
            raise ValueError("Target URL mismatch.")

        if [
            item.test_id for item in plan.tests
        ] != [
            item.test_id for item in execution.results
        ]:
            raise ValueError("Execution test IDs mismatch.")

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        scan_type = (
            "regression"
            if parent_scan_id
            else "initial"
        )

        plan_json = serialize_json(
            plan.model_dump(mode="json")
        )

        plan_hash = calculate_plan_hash(plan)

        execution_json = serialize_json(
            execution.model_dump(mode="json")
        )

        report = {
            **report,
            "persisted": True,
            "created_at": created_at,
            "plan_hash": plan_hash,
            "scan_type": scan_type,
            "parent_scan_id": parent_scan_id,
            "storage_warning": None,
        }

        report_json = serialize_json(report)

        payload_size = sum(
            len(item.encode("utf-8"))
            for item in (
                plan_json,
                execution_json,
                report_json,
            )
        )

        if payload_size > MAX_REPORT_BYTES:
            raise ValueError(
                "Scan exceeds the storage size limit."
            )

        with database_connection(
            self.path
        ) as connection:

            connection.execute("BEGIN IMMEDIATE")

            stored_count = connection.execute(
                "SELECT COUNT(*) FROM scans"
            ).fetchone()[0]

            if stored_count >= MAX_STORED_REPORTS:
                raise ValueError(
                    "The scan storage limit has been reached."
                )

            if parent_scan_id:

                parent = connection.execute(
                    """
                    SELECT plan_hash
                    FROM scans
                    WHERE scan_id = ?
                    """,
                    (parent_scan_id,),
                ).fetchone()

                if parent is None:
                    raise ValueError(
                        "Original scan was not found."
                    )

                if parent["plan_hash"] != plan_hash:
                    raise ValueError(
                        "Regression plan integrity mismatch."
                    )

            connection.execute(
                """
                INSERT INTO scans (
                    scan_id,
                    parent_scan_id,
                    scan_type,
                    target_url,
                    created_at,
                    ai_model,
                    requirements,
                    plan_json,
                    plan_hash,
                    execution_json,
                    report_json,
                    total_tests,
                    passed_tests,
                    failed_tests,
                    duration_ms
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    scan_id,
                    parent_scan_id,
                    scan_type,
                    target_url,
                    created_at,
                    ai_model,
                    requirements,
                    plan_json,
                    plan_hash,
                    execution_json,
                    report_json,
                    execution.summary.total,
                    execution.summary.passed,
                    execution.summary.failed,
                    duration_ms,
                ),
            )

        return {
            "scan_id": scan_id,
            "created_at": created_at,
            "scan_type": scan_type,
            "plan_hash": plan_hash,
            "parent_scan_id": parent_scan_id,
        }

    def get(self, scan_id: str) -> dict | None:

        with database_connection(
            self.path
        ) as connection:

            row = connection.execute(
                """
                SELECT *
                FROM scans
                WHERE scan_id = ?
                """,
                (scan_id,),
            ).fetchone()

        if row is None:
            return None

        result = dict(row)

        plan = TestPlan.model_validate_json(
            result.pop("plan_json")
        )

        if (
            calculate_plan_hash(plan)
            != result["plan_hash"]
        ):
            raise ValueError(
                "Stored plan integrity check failed."
            )

        execution = (
            ExecuteTestsResponse.model_validate_json(
                result.pop("execution_json")
            )
        )

        result["plan"] = plan.model_dump(
            mode="json"
        )

        result["execution"] = execution.model_dump(
            mode="json"
        )

        result["report"] = json.loads(
            result.pop("report_json")
        )

        return result

    def list_scans(
        self,
        limit: int = DEFAULT_HISTORY_LIMIT,
        offset: int = 0,
    ) -> list[dict]:

        limit = max(
            1,
            min(limit, MAX_HISTORY_LIMIT),
        )

        offset = max(0, offset)

        with database_connection(
            self.path
        ) as connection:

            rows = connection.execute(
                """
                SELECT
                    scan_id,
                    parent_scan_id,
                    scan_type,
                    target_url,
                    created_at,
                    ai_model,
                    total_tests,
                    passed_tests,
                    failed_tests,
                    duration_ms,
                    plan_hash
                FROM scans
                ORDER BY created_at DESC, scan_id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


scan_repository = ScanRepository()
