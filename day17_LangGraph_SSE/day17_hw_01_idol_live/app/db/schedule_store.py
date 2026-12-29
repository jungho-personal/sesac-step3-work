"""데이터 접근 계층: schedules 표를 읽고 저장합니다."""

import sqlite3
from typing import Any


# 일정에는 아이돌 번호만 있어 idols 표와 JOIN 해 이름을 함께 읽습니다
SELECT_SCHEDULE = """SELECT schedule_number, schedules.idol_number, idols.name AS idol_name, title, kind, starts_at
FROM schedules JOIN idols ON idols.idol_number = schedules.idol_number"""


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
        f"""{SELECT_SCHEDULE}
        WHERE (:idol_number IS NULL OR schedules.idol_number = :idol_number)
            AND (:month IS NULL OR substr(starts_at, 1, 7) = :month)
        ORDER BY starts_at, schedule_number""",
        {"idol_number": idol_number, "month": month},
    ).fetchall()


def add_schedule(
    connection: sqlite3.Connection, idol_number: int, title: str, kind: str, starts_at: str
) -> dict[str, Any] | None:
    """일정 하나를 저장하고 저장한 일정을 돌려줍니다. 그 아이돌의 같은 시각에 일정이 있으면 None 을 돌려줍니다."""
    added = connection.execute(
        """INSERT INTO schedules (idol_number, title, kind, starts_at) VALUES (?, ?, ?, ?)
        ON CONFLICT (idol_number, starts_at) DO NOTHING RETURNING schedule_number""",
        (idol_number, title, kind, starts_at),
    ).fetchone()
    if added is None:
        return None
    return connection.execute(f"{SELECT_SCHEDULE} WHERE schedule_number = ?", (added["schedule_number"],)).fetchone()


def find_upcoming_schedules(connection: sqlite3.Connection, idol_number: int, now: str) -> list[dict[str, Any]]:
    """아이돌 한 명의 지금 이후 일정을 시각이 빠른 차례로 읽습니다."""
    return connection.execute(
        f"{SELECT_SCHEDULE} WHERE schedules.idol_number = ? AND starts_at >= ? ORDER BY starts_at", (idol_number, now)
    ).fetchall()
