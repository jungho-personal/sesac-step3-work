"""서비스 계층: 회원 가입, 로그인, 회원 확인입니다."""

import hashlib
import secrets
import sqlite3
from typing import Any

from app.core.config import MANAGER_LOGIN_ID, MANAGER_NICKNAME, MANAGER_PASSWORD
from app.db import user_store


# 해시: 원래 값으로 되돌릴 수 없게 바꾼 값입니다. DB 에는 비밀번호 대신 해시를 저장합니다
# salt: 해시를 만들 때 섞는 무작위 값입니다. 비밀번호가 같은 회원끼리도 해시가 달라집니다
# scrypt: 일부러 메모리와 시간을 많이 쓰는 해시 함수입니다. n, r, p 는 OWASP 가 권하는 설정 가운데 하나입니다
def hash_password(password: str, salt: bytes) -> str:
    """비밀번호를 해시해 "salt$해시" 형식으로 돌려줍니다."""
    return f"{salt.hex()}${hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=5).hex()}"


def verify_password(password: str, saved: str) -> bool:
    """입력한 비밀번호를 저장할 때와 같은 salt 로 해시해, 저장된 값과 비교합니다."""
    salt = bytes.fromhex(saved.split("$")[0])
    return secrets.compare_digest(hash_password(password, salt), saved)


def hash_token(token: str) -> str:
    """토큰을 해시합니다. 토큰은 짐작할 수 없는 긴 무작위 값이라 느린 해시가 필요 없습니다."""
    return hashlib.sha256(token.encode()).hexdigest()


def sign_up(
    connection: sqlite3.Connection, login_id: str, password: str, nickname: str, role: str = "fan"
) -> dict[str, Any] | None:
    """새 회원을 저장합니다. 이미 있는 아이디면 None 을 돌려줍니다."""
    password_hash = hash_password(password, salt=secrets.token_bytes(16))
    with connection:
        return user_store.add_user(connection, login_id, password_hash, nickname, role)


def create_manager(connection: sqlite3.Connection) -> None:
    """매니저 계정이 없으면 만듭니다."""
    if user_store.find_by_login_id(connection, MANAGER_LOGIN_ID) is None:
        sign_up(connection, MANAGER_LOGIN_ID, MANAGER_PASSWORD, MANAGER_NICKNAME, role="manager")


def login(connection: sqlite3.Connection, login_id: str, password: str) -> str | None:
    """아이디와 비밀번호가 맞으면 토큰을 만들어 돌려줍니다. 틀리면 None 을 돌려줍니다."""
    user = user_store.find_by_login_id(connection, login_id)
    if user is None or not verify_password(password, user["password_hash"]):
        return None
    token = secrets.token_urlsafe(32)
    with connection:
        user_store.add_session(connection, hash_token(token), user["user_number"])
    return token


def find_user(connection: sqlite3.Connection, token: str) -> dict[str, Any] | None:
    """토큰의 주인인 회원을 찾습니다. 틀리거나 만료된 토큰이면 None 을 돌려줍니다."""
    return user_store.find_by_token_hash(connection, hash_token(token))
