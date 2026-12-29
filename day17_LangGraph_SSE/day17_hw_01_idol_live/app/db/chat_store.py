"""데이터 접근 계층: 팬과 아이돌이 나눈 대화를 읽고 저장합니다."""

import sqlite3
from typing import Any


def add_chat(
    connection: sqlite3.Connection,
    user_number: int,
    idol_number: int,
    sender: str,
    message: str,
    photo_url: str | None,
    created_at: str,
) -> None:
    """메시지 하나를 저장합니다."""
    connection.execute(
        "INSERT INTO chats (user_number, idol_number, sender, message, photo_url, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user_number, idol_number, sender, message, photo_url, created_at),
    )


def find_chats(connection: sqlite3.Connection, user_number: int, idol_number: int) -> list[dict[str, Any]]:
    """팬 한 명과 아이돌 한 명이 나눈 대화를 오래된 차례로 모두 읽습니다."""
    return connection.execute(
        "SELECT * FROM chats WHERE user_number = ? AND idol_number = ? ORDER BY chat_number", (user_number, idol_number)
    ).fetchall()


def find_recent_chats(connection: sqlite3.Connection, user_number: int, idol_number: int, limit: int) -> list[dict[str, Any]]:
    """가장 최근 메시지를 limit 개까지 오래된 차례로 읽습니다."""
    rows = connection.execute(
        "SELECT * FROM chats WHERE user_number = ? AND idol_number = ? ORDER BY chat_number DESC LIMIT ?",
        (user_number, idol_number, limit),
    ).fetchall()
    return rows[::-1]
