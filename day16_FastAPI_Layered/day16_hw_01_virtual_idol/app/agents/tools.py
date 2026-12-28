"""에이전트 계층: 아이돌이 쓰는 도구 세 개입니다."""

import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from langchain.tools import ToolRuntime, tool

from app.agents.photo import draw_photo
from app.agents.prompts import format_time
from app.db import memo_store, photo_store, schedule_store

logger = logging.getLogger(__name__)

DAILY_PHOTO_LIMIT = 3  # 팬 한 명이 하루에 받는 사진 수
SCENE_LENGTH = 200  # Codex 에 보내는 장면 설명의 최대 글자 수


# 실행 컨텍스트: 에이전트를 실행할 때 코드가 도구에 넘겨주는 값입니다. 모델이 정하지 않습니다
# 회원 번호를 모델이 정하는 인자로 두면 다른 팬의 메모를 다룰 수 있어 여기에 담습니다
@dataclass
class ChatContext:
    """대화 한 번에 쓰는 값입니다. photo_url 은 사진 보내기 도구가 채웁니다."""

    connection: sqlite3.Connection
    user_number: int
    idol: dict[str, Any]
    memos: list[dict[str, Any]]
    now: datetime
    photo_requested: bool = False
    photo_url: str | None = None


@tool
def find_my_schedules(runtime: ToolRuntime[ChatContext]) -> str:
    """내(아이돌)가 앞으로 할 일정을 빠른 차례로 찾습니다. 팬이 라이브, 팬미팅, 신곡, 일정, 언제 볼 수 있는지를 물으면 답하기 전에 먼저 부릅니다."""
    logger.info("도구 find_my_schedules()")
    context = runtime.context
    schedules = schedule_store.find_upcoming_schedules(
        context.connection, context.idol["idol_number"], f"{context.now:%Y-%m-%dT%H:%M}"
    )
    if not schedules:
        return "앞으로 정해진 일정이 없습니다."
    return "\n".join(
        f"{format_time(datetime.fromisoformat(row['starts_at']))} [{row['kind']}] {row['title']}" for row in schedules
    )


@tool
def remember_fan(content: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 말한 자기 이야기를 메모로 저장합니다. 팬이 할 일, 있었던 일, 기분, 고민, 취향을 말하면 기억해 달라고 하지 않아도 답하기 전에 먼저 부릅니다. 예: "나 내일 시험이야", "나 떡볶이 좋아해", "요즘 잠을 못 자". 질문이나 인사에는 부르지 않습니다. content 에는 "내일 시험을 본다"처럼 팬에 대한 사실만 짧은 문장으로 적습니다."""
    logger.info("도구 remember_fan()")  # 팬의 개인적인 이야기라 내용은 로그에 남기지 않습니다
    context = runtime.context
    if any(memo["content"] == content for memo in context.memos):
        return "이미 기억하고 있습니다."
    with context.connection:
        memo_store.add_memo(
            context.connection, context.user_number, context.idol["idol_number"], content,
            f"{context.now:%Y-%m-%dT%H:%M:%S}",
        )
    return "기억했습니다."


@tool
def send_photo(scene: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 부탁한 장면의 내 사진을 그려 보냅니다. 팬이 사진을 부탁하면 답하기 전에 먼저 부릅니다. scene 에는 장소, 행동, 표정을 한국어 한두 문장으로 적습니다. 금지된 사진이면 부르지 않습니다."""
    logger.info("도구 send_photo()")
    context = runtime.context
    if context.photo_requested:
        return "답 하나에 사진은 한 장만 보냅니다."
    context.photo_requested = True
    with context.connection:
        photo_number = photo_store.reserve_photo(
            context.connection, context.user_number, f"{context.now:%Y-%m-%d}", DAILY_PHOTO_LIMIT
        )
    if photo_number is None:
        return f"오늘 보낼 사진 {DAILY_PHOTO_LIMIT}장을 다 보내서 보내지 못했습니다. 내일 다시 부탁하라고 말합니다."
    file_name = draw_photo(context.idol, scene[:SCENE_LENGTH])
    if file_name is None:
        with context.connection:
            photo_store.cancel_photo(context.connection, photo_number)
        return "사진을 만들지 못해 보내지 못했습니다. 미안하다고 말합니다."
    context.photo_url = f"/photos/{file_name}"
    return "사진을 보냈습니다."
