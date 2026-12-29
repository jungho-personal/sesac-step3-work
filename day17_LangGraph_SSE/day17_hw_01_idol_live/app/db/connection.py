"""데이터 접근 계층: SQLite DB 에 연결하고, 서버가 켜질 때 표와 처음 데이터를 준비합니다."""

import json
import logging
import sqlite3
from typing import Any

from app.core.config import DATA_DIR, DB_PATH
from app.db import idol_store, schedule_store

logger = logging.getLogger(__name__)

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS idols (
    idol_number INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    image TEXT NOT NULL,
    age INTEGER NOT NULL,
    personality TEXT NOT NULL,
    speaking_style TEXT NOT NULL,
    world TEXT NOT NULL,
    look TEXT NOT NULL,
    likes TEXT NOT NULL,  -- JSON 글자로 저장한 목록
    catchphrase TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS schedules (
    schedule_number INTEGER PRIMARY KEY,
    idol_number INTEGER NOT NULL REFERENCES idols (idol_number),
    title TEXT NOT NULL,
    kind TEXT NOT NULL,
    starts_at TEXT NOT NULL,  -- 2027-01-05T20:00 형식의 한국 시각
    UNIQUE (idol_number, starts_at)
);
CREATE TABLE IF NOT EXISTS users (
    user_number INTEGER PRIMARY KEY,
    login_id TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nickname TEXT NOT NULL,
    role TEXT NOT NULL  -- fan 또는 manager
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_number INTEGER NOT NULL REFERENCES users (user_number),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS memos (
    memo_number INTEGER PRIMARY KEY,
    user_number INTEGER NOT NULL REFERENCES users (user_number),
    idol_number INTEGER NOT NULL REFERENCES idols (idol_number),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL  -- 한국 시각
);
CREATE TABLE IF NOT EXISTS chats (
    chat_number INTEGER PRIMARY KEY,
    user_number INTEGER NOT NULL REFERENCES users (user_number),
    idol_number INTEGER NOT NULL REFERENCES idols (idol_number),
    sender TEXT NOT NULL,  -- user 또는 idol
    message TEXT NOT NULL,
    photo_url TEXT,
    created_at TEXT NOT NULL  -- 한국 시각
);
CREATE TABLE IF NOT EXISTS photos (
    photo_number INTEGER PRIMARY KEY,
    user_number INTEGER NOT NULL REFERENCES users (user_number),
    day TEXT NOT NULL  -- 한국 날짜
);
"""


def open_connection() -> sqlite3.Connection:
    """DB 연결을 열어 돌려줍니다. 읽은 행은 딕셔너리로 나옵니다."""
    # FastAPI 는 def 함수를 여러 스레드에서 실행하므로, 연 스레드가 아니어도 연결을 쓰게 합니다
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = lambda cursor, row: {column[0]: value for column, value in zip(cursor.description, row)}
    return connection


def read_json(file_name: str) -> list[dict[str, Any]]:
    """data 폴더의 JSON 파일을 읽습니다."""
    return json.loads((DATA_DIR / file_name).read_text(encoding="utf-8"))


def prepare_db() -> None:
    """표를 만들고 데이터를 넣습니다. 아이돌은 켤 때마다 JSON 내용으로 고치고, 일정은 표가 비었을 때만 넣습니다."""
    connection = open_connection()
    try:
        connection.executescript(CREATE_TABLES)
        with connection:  # 안의 코드가 끝나면 저장(commit)합니다
            idols = [{**idol, "likes": json.dumps(idol["likes"], ensure_ascii=False)} for idol in read_json("idols.json")]
            idol_store.save_idols(connection, idols)
            if schedule_store.count_schedules(connection) == 0:  # 매니저가 등록한 일정을 지키려고 처음에만 넣습니다
                schedule_store.add_schedules(connection, read_json("schedules.json"))
    finally:
        connection.close()
    logger.info("DB 를 준비했습니다")
