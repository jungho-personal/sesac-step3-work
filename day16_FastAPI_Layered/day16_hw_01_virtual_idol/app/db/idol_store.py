"""데이터 접근 계층: idols 표를 읽고 저장합니다."""

import sqlite3
from typing import Any


def save_idols(connection: sqlite3.Connection, idols: list[dict[str, Any]]) -> None:
    """아이돌을 저장합니다. 이미 있는 번호면 새 내용으로 고칩니다."""
    connection.executemany(
        """INSERT INTO idols (idol_number, name, image, age, personality, speaking_style, world, look, likes, catchphrase)
        VALUES (:idol_number, :name, :image, :age, :personality, :speaking_style, :world, :look, :likes, :catchphrase)
        ON CONFLICT (idol_number) DO UPDATE SET
            name = excluded.name, image = excluded.image, age = excluded.age, personality = excluded.personality,
            speaking_style = excluded.speaking_style, world = excluded.world, look = excluded.look,
            likes = excluded.likes, catchphrase = excluded.catchphrase""",
        idols,
    )


def find_idols(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    """아이돌을 모두 번호 차례로 읽습니다."""
    return connection.execute("SELECT * FROM idols ORDER BY idol_number").fetchall()


def find_idol(connection: sqlite3.Connection, idol_number: int) -> dict[str, Any] | None:
    """번호로 아이돌 한 명을 찾습니다. 없으면 None 을 돌려줍니다."""
    return connection.execute("SELECT * FROM idols WHERE idol_number = ?", (idol_number,)).fetchone()
