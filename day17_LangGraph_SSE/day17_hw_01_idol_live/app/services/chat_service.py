"""서비스 계층: 아이돌과 대화하기와 지난 대화 보기입니다."""

import logging
import sqlite3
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


def send_message(
    agent: Agent, connection: sqlite3.Connection, user_number: int, idol: dict[str, Any], message: str
) -> dict[str, Any] | None:
    """팬의 말에 대한 답과 사진 주소를 돌려줍니다. 모델이 답하지 못하면 대화를 저장하지 않고 None 을 돌려줍니다."""
    idol_number = idol["idol_number"]
    now = datetime.now(KST)
    context = ChatContext(
        connection=connection,
        user_number=user_number,
        idol=idol,
        memos=memo_store.find_idol_memos(connection, user_number, idol_number),
        now=now,
    )
    recent = to_messages(chat_store.find_recent_chats(connection, user_number, idol_number, RECENT_LIMIT))
    try:
        result = agent.invoke({"messages": [*recent, HumanMessage(message)]}, context=context)
    except (OpenAIError, ModelCallLimitExceededError) as error:  # ChatUpstage 의 오류는 OpenAIError 로 나옵니다
        logger.error("모델이 답하지 못했습니다: %s", type(error).__name__)
        return None
    answer = result["messages"][-1].text.strip()
    if not answer:
        logger.error("모델의 답이 비어 있습니다")
        return None
    with connection:  # 팬의 말과 아이돌의 답을 함께 저장합니다
        chat_store.add_chat(connection, user_number, idol_number, "user", message, None, f"{now:%Y-%m-%dT%H:%M:%S}")
        chat_store.add_chat(
            connection, user_number, idol_number, "idol", answer, context.photo_url, f"{datetime.now(KST):%Y-%m-%dT%H:%M:%S}"
        )
    return {"answer": answer, "photo_url": context.photo_url}
