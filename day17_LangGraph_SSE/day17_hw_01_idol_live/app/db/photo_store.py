"""데이터 접근 계층: 팬이 하루에 받은 사진을 셉니다."""

import sqlite3


def reserve_photo(connection: sqlite3.Connection, user_number: int, day: str, daily_limit: int) -> int | None:
    """그날의 사진 한 장을 예약하고 번호를 돌려줍니다. 이미 daily_limit 장이면 None 을 돌려줍니다."""
    # 세기와 저장을 SQL 하나로 합니다. 나누면 동시에 부탁할 때 정한 수보다 많이 그릴 수 있습니다
    reserved = connection.execute(
        """INSERT INTO photos (user_number, day)
        SELECT :user_number, :day
        WHERE (SELECT COUNT(*) FROM photos WHERE user_number = :user_number AND day = :day) < :daily_limit
        RETURNING photo_number""",
        {"user_number": user_number, "day": day, "daily_limit": daily_limit},
    ).fetchone()
    return reserved["photo_number"] if reserved else None


def cancel_photo(connection: sqlite3.Connection, photo_number: int) -> None:
    """그리지 못한 사진의 예약을 취소합니다."""
    connection.execute("DELETE FROM photos WHERE photo_number = ?", (photo_number,))
