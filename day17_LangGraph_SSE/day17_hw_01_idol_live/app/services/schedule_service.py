"""서비스 계층: 일정 조회와 등록입니다."""

import sqlite3
from typing import Any

from app.db import schedule_store


def read_schedules(connection: sqlite3.Connection, idol_number: int | None, month: str | None) -> list[dict[str, Any]]:
    """아이돌과 달로 고른 일정을 돌려줍니다. 둘 다 없으면 모든 일정입니다."""
    return schedule_store.find_schedules(connection, idol_number, month)


def add_schedule(
    connection: sqlite3.Connection, idol_number: int, title: str, kind: str, starts_at: str
) -> dict[str, Any] | None:
    """일정을 등록합니다. 그 아이돌의 같은 시각에 이미 일정이 있으면 None 을 돌려줍니다."""
    with connection:
        return schedule_store.add_schedule(connection, idol_number, title, kind, starts_at)
