"""API 계층: 대화 엔드포인트입니다. 로그인한 회원이 자기 대화만 봅니다."""

import json
from collections.abc import AsyncIterable
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.api.deps import UserDep
from app.api.schemas import Chat, ChatRequest, ChatResponse
from app.core.deps import AgentDep, ConnectionDep
from app.services import chat_service, idol_service

router = APIRouter(
    prefix="/idols/{idol_number}/chats",
    tags=["대화"],
    responses={401: {"description": "토큰이 없거나 틀리거나 만료됨"}, 404: {"description": "없는 아이돌"}},
)


def get_idol(idol_number: int, user: UserDep, connection: ConnectionDep) -> dict[str, Any]:
    """로그인을 확인한 뒤 주소의 아이돌을 찾습니다. 없으면 404 로 답합니다."""
    idol = idol_service.read_idol(connection, idol_number)
    if idol is None:
        raise HTTPException(status_code=404, detail=f"{idol_number}번 아이돌을 찾을 수 없습니다.")
    return idol


IdolDep = Annotated[dict[str, Any], Depends(get_idol)]


@router.post("", response_model=ChatResponse, responses={502: {"description": "AI 모델이 답하지 못함"}})
def send_message(
    request: ChatRequest, idol: IdolDep, user: UserDep, connection: ConnectionDep, agent: AgentDep
) -> dict[str, Any]:
    """아이돌에게 말을 보내고 답과 사진 주소를 받습니다. 사진이 없으면 photo_url 은 null 입니다."""
    reply = chat_service.send_message(agent, connection, user["user_number"], idol, request.message)
    if reply is None:
        raise HTTPException(status_code=502, detail="아이돌이 지금 답하지 못했습니다. 잠시 뒤 다시 보내 주세요.")
    return reply


@router.post("/stream", response_class=EventSourceResponse)
async def stream_message(
    request: ChatRequest, idol: IdolDep, user: UserDep, connection: ConnectionDep, agent: AgentDep
) -> AsyncIterable[ServerSentEvent]:
    """아이돌에게 말을 보내고 답을 SSE 이벤트로 받습니다. status(지금 하는 일), token(답의 글), done(끝과 사진 주소) 순서입니다."""
    async for name, data in chat_service.stream_message(agent, connection, user["user_number"], idol, request.message):
        yield ServerSentEvent(event=name, raw_data=json.dumps(data, ensure_ascii=False))


@router.get("", response_model=list[Chat])
def read_chats(idol: IdolDep, user: UserDep, connection: ConnectionDep) -> list[dict[str, Any]]:
    """이 아이돌과 나눈 대화와 받은 사진을 오래된 차례로 돌려줍니다."""
    return chat_service.read_chats(connection, user["user_number"], idol["idol_number"])
