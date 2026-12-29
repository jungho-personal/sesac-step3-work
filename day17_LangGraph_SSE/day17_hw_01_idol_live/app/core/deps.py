"""공용: 여러 라우터가 함께 쓰는 의존성입니다."""

import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from langchain_core.language_models import BaseChatModel
from langchain_upstage import ChatUpstage

from app.agents.idol_agent import Agent, build_agent
from app.core.config import Settings
from app.db.connection import open_connection, prepare_db
from app.services import auth_service


def prepare() -> None:
    """서버가 켜질 때 한 번, 표와 데이터를 준비하고 매니저 계정을 만듭니다."""
    prepare_db()
    connection = open_connection()
    try:
        auth_service.create_manager(connection)
    finally:
        connection.close()


def get_connection(_: Annotated[None, Depends(prepare, scope="lifespan")]) -> Iterator[sqlite3.Connection]:
    """요청마다 DB 연결을 열고, 요청이 끝나면 닫습니다. 표와 데이터는 서버가 켜질 때 prepare 가 한 번 준비합니다."""
    connection = open_connection()
    try:
        yield connection
    finally:
        connection.close()


# ConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면 FastAPI 가 DB 연결을 넣어 줍니다
ConnectionDep = Annotated[sqlite3.Connection, Depends(get_connection)]


def get_llm() -> BaseChatModel:
    """서버가 켜질 때 답 모델을 한 번 만듭니다."""
    settings = Settings()
    if settings.upstage_api_key is None:
        raise RuntimeError("UPSTAGE_API_KEY 를 찾지 못했습니다. 저장소 맨 위 .env 에 UPSTAGE_API_KEY=키 한 줄을 적습니다.")
    return ChatUpstage(
        model="solar-mini-4-5",
        api_key=settings.upstage_api_key,
        base_url="https://api.upstage.ai/v1",
        temperature=0,
        timeout=60,  # 모델이 답하지 않을 때 기다리는 시간(초)
    )


def get_agent(llm: Annotated[BaseChatModel, Depends(get_llm, scope="lifespan")]) -> Agent:
    """서버가 켜질 때 에이전트를 한 번 만들고, 모든 요청이 함께 씁니다."""
    return build_agent(llm)


AgentDep = Annotated[Agent, Depends(get_agent, scope="lifespan")]
