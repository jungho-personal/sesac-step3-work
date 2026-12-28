"""서비스 계층: 아이돌 조회입니다."""

import json
import sqlite3
from typing import Any

from app.db import idol_store


def to_profile(row: dict[str, Any]) -> dict[str, Any]:
    """DB 의 행을 프로필로 바꿉니다. likes 는 목록으로, 사진 파일 이름은 주소로 바꿉니다."""
    return {**row, "likes": json.loads(row["likes"]), "image_url": f"/profiles/{row['image']}"}


def read_idols(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    """아이돌을 모두 돌려줍니다."""
    return [to_profile(row) for row in idol_store.find_idols(connection)]


def read_idol(connection: sqlite3.Connection, idol_number: int) -> dict[str, Any] | None:
    """아이돌 한 명을 돌려줍니다. 없으면 None 을 돌려줍니다. 404 로 답하는 일은 API 계층이 합니다."""
    row = idol_store.find_idol(connection, idol_number)
    return to_profile(row) if row else None
