"""서비스 계층: 메모 보기와 지우기입니다."""

import sqlite3
from typing import Any

from app.db import memo_store


def read_memos(connection: sqlite3.Connection, user_number: int) -> list[dict[str, Any]]:
    """회원 한 명의 메모를 돌려줍니다."""
    return memo_store.find_memos(connection, user_number)


def delete_memo(connection: sqlite3.Connection, user_number: int, memo_number: int) -> bool:
    """내 메모를 지웁니다. 없는 메모나 다른 팬의 메모면 False 를 돌려줍니다."""
    with connection:
        return memo_store.delete_memo(connection, user_number, memo_number)
