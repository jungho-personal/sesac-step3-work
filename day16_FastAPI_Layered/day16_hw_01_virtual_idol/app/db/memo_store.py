"""데이터 접근 계층: 아이돌이 팬에 대해 남긴 메모를 읽고 지웁니다."""

import sqlite3
from typing import Any


def find_memos(connection: sqlite3.Connection, user_number: int) -> list[dict[str, Any]]:
    """회원 한 명의 메모를 저장한 차례로 읽습니다."""
    return connection.execute(
        """SELECT memo_number, memos.idol_number, idols.name AS idol_name, content, created_at
        FROM memos JOIN idols ON idols.idol_number = memos.idol_number
        WHERE user_number = ? ORDER BY memo_number""",
        (user_number,),
    ).fetchall()


def delete_memo(connection: sqlite3.Connection, user_number: int, memo_number: int) -> bool:
    """회원 번호와 메모 번호가 모두 맞는 메모를 지웁니다. 지운 메모가 있으면 True 를 돌려줍니다."""
    deleted = connection.execute("DELETE FROM memos WHERE memo_number = ? AND user_number = ?", (memo_number, user_number))
    return deleted.rowcount == 1
