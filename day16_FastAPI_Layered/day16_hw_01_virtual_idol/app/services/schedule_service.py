"""서비스 계층: 일정 조회입니다."""

import sqlite3
from typing import Any

from app.db import schedule_store


def read_schedules(connection: sqlite3.Connection, idol_number: int | None, month: str | None) -> list[dict[str, Any]]:
    """아이돌과 달로 고른 일정을 돌려줍니다. 둘 다 없으면 모든 일정입니다."""
    return schedule_store.find_schedules(connection, idol_number, month)
