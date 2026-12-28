"""데이터 접근 계층: schedules 표를 읽고 저장합니다."""

import sqlite3
from typing import Any


def count_schedules(connection: sqlite3.Connection) -> int:
    """일정의 수를 셉니다."""
    return connection.execute("SELECT COUNT(*) AS total FROM schedules").fetchone()["total"]


def add_schedules(connection: sqlite3.Connection, schedules: list[dict[str, Any]]) -> None:
    """일정 여러 개를 저장합니다."""
    connection.executemany(
        """INSERT INTO schedules (schedule_number, idol_number, title, kind, starts_at)
        VALUES (:schedule_number, :idol_number, :title, :kind, :starts_at)""",
        schedules,
    )


def find_schedules(connection: sqlite3.Connection, idol_number: int | None, month: str | None) -> list[dict[str, Any]]:
    """일정을 시각이 빠른 차례로 읽습니다. 값이 None 인 조건은 거르지 않습니다."""
    return connection.execute(
        """SELECT schedule_number, schedules.idol_number, idols.name AS idol_name, title, kind, starts_at
        FROM schedules JOIN idols ON idols.idol_number = schedules.idol_number
        WHERE (:idol_number IS NULL OR schedules.idol_number = :idol_number)
            AND (:month IS NULL OR substr(starts_at, 1, 7) = :month)
        ORDER BY starts_at, schedule_number""",
        {"idol_number": idol_number, "month": month},
    ).fetchall()
