"""공용: 여러 라우터가 함께 쓰는 의존성입니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends

from app.db.connection import open_connection, prepare_db


def get_connection(_: Annotated[None, Depends(prepare_db, scope="lifespan")]) -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고, 요청이 끝나면 닫습니다. 표와 데이터는 서버가 켜질 때 prepare_db 가 한 번 준비합니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


# ConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면 FastAPI 가 DB 연결을 넣어 줍니다
ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]
