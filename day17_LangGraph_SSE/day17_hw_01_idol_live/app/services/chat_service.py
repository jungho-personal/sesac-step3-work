"""서비스 계층: 아이돌과 대화하기와 지난 대화 보기입니다."""

import logging
import sqlite3
from collections.abc import AsyncIterator
from datetime import datetime
from typing import Any

from langchain.agents.middleware.model_call_limit import ModelCallLimitExceededError
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from openai import OpenAIError

from app.agents.idol_agent import Agent
from app.agents.tools import ChatContext
from app.core.config import KST
from app.db import chat_store, memo_store

logger = logging.getLogger(__name__)

RECENT_LIMIT = 10  # 모델에 보내는 최근 메시지 수
STATUS_TEXT = {  # 도구를 쓰기 시작할 때 팬에게 보여 줄 안내
    "find_my_schedules": "일정을 찾고 있습니다",
    "remember_fan": "기억하고 있습니다",
    "send_photo": "사진을 그리고 있습니다",
}


def to_messages(chats: list[dict[str, Any]]) -> list[BaseMessage]:
    """저장한 대화를 모델에 보낼 메시지로 바꿉니다."""
    messages: list[BaseMessage] = []
    request = ""  # 바로 앞에서 팬이 한 말
    for chat in chats:
        if chat["sender"] == "user":
            request = chat["message"]
            messages.append(HumanMessage(request))
            continue
        if chat["photo_url"]:
            # 사진을 보낸 답에는 도구를 부른 기록을 되살립니다. 없으면 모델이 도구를 부르지 않고 "보냈다"는 말만 따라 합니다
            call_id = f"photo-{chat['chat_number']}"
            messages.append(AIMessage("", tool_calls=[{"name": "send_photo", "args": {"scene": request}, "id": call_id}]))
            messages.append(ToolMessage("사진을 보냈습니다.", tool_call_id=call_id))
        messages.append(AIMessage(chat["message"]))
    return messages


def read_chats(connection: sqlite3.Connection, user_number: int, idol_number: int) -> list[dict[str, Any]]:
    """팬이 이 아이돌과 나눈 대화를 돌려줍니다."""
    return chat_store.find_chats(connection, user_number, idol_number)


def prepare_chat(
    connection: sqlite3.Connection, user_number: int, idol: dict[str, Any], message: str
) -> tuple[dict[str, Any], ChatContext]:
    """에이전트에 보낼 메시지와 실행 컨텍스트를 만듭니다."""
    idol_number = idol["idol_number"]
    context = ChatContext(
        connection=connection,
        user_number=user_number,
        idol=idol,
        memos=memo_store.find_idol_memos(connection, user_number, idol_number),
        now=datetime.now(KST),
    )
    recent = to_messages(chat_store.find_recent_chats(connection, user_number, idol_number, RECENT_LIMIT))
    return {"messages": [*recent, HumanMessage(message)]}, context


def save_chat(context: ChatContext, message: str, answer: str) -> None:
    """팬의 말과 아이돌의 답을 함께 저장합니다."""
    connection, user_number, idol_number = context.connection, context.user_number, context.idol["idol_number"]
    with connection:
        chat_store.add_chat(connection, user_number, idol_number, "user", message, None, f"{context.now:%Y-%m-%dT%H:%M:%S}")
        chat_store.add_chat(
            connection, user_number, idol_number, "idol", answer, context.photo_url, f"{datetime.now(KST):%Y-%m-%dT%H:%M:%S}"
        )


def send_message(
    agent: Agent, connection: sqlite3.Connection, user_number: int, idol: dict[str, Any], message: str
) -> dict[str, Any] | None:
    """팬의 말에 대한 답과 사진 주소를 돌려줍니다. 모델이 답하지 못하면 대화를 저장하지 않고 None 을 돌려줍니다."""
    messages, context = prepare_chat(connection, user_number, idol, message)
    try:
        result = agent.invoke(messages, context=context)
    except (OpenAIError, ModelCallLimitExceededError) as error:  # ChatUpstage 의 오류는 OpenAIError 로 나옵니다
        logger.error("모델이 답하지 못했습니다: %s", type(error).__name__)
        return None
    answer = result["messages"][-1].text.strip()
    if not answer:
        logger.error("모델의 답이 비어 있습니다")
        return None
    save_chat(context, message, answer)
    return {"answer": answer, "photo_url": context.photo_url}


async def stream_message(
    agent: Agent, connection: sqlite3.Connection, user_number: int, idol: dict[str, Any], message: str
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """답을 만드는 대로 (이벤트 이름, 내용) 을 돌려줍니다. 모델이 답하지 못하면 대화를 저장하지 않고 done 없이 끝냅니다."""
    messages, context = prepare_chat(connection, user_number, idol, message)
    answer = ""
    try:
        # updates: 노드가 끝날 때마다 그 결과가 옵니다. messages: 글 조각이 나올 때마다 (조각, 정보) 가 옵니다
        async for mode, value in agent.astream(messages, context=context, stream_mode=["updates", "messages"]):
            if mode == "updates" and "model" in value:  # 모델이 도구를 골랐고, 도구는 아직 실행되기 전입니다
                for tool_call in value["model"]["messages"][-1].tool_calls:
                    yield "status", {"text": STATUS_TEXT[tool_call["name"]]}
            elif mode == "messages":
                chunk, info = value
                if info["langgraph_node"] == "model" and chunk.text:  # 도구가 돌려준 글은 보내지 않습니다
                    answer += chunk.text
                    yield "token", {"text": chunk.text}
    except (OpenAIError, ModelCallLimitExceededError) as error:
        logger.error("모델이 답하지 못했습니다: %s", type(error).__name__)
        return
    if not answer.strip():
        logger.error("모델의 답이 비어 있습니다")
        return
    save_chat(context, message, answer.strip())
    yield "done", {"photo_url": context.photo_url}
