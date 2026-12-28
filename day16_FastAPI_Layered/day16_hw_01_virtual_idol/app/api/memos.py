"""API 계층: 메모 엔드포인트입니다. 로그인한 회원이 자기 메모만 보고 지웁니다."""

from typing import Any

from fastapi import APIRouter, HTTPException

from app.api.deps import UserDep
from app.api.schemas import Memo
from app.core.deps import ConnectionDep
from app.services import memo_service

router = APIRouter(prefix="/memos", tags=["메모"], responses={401: {"description": "토큰이 없거나 틀리거나 만료됨"}})


@router.get("", response_model=list[Memo])
def read_memos(user: UserDep, connection: ConnectionDep) -> list[dict[str, Any]]:
    """아이돌이 나에 대해 남긴 메모를 돌려줍니다."""
    return memo_service.read_memos(connection, user["user_number"])


@router.delete("/{memo_number}", status_code=204, responses={404: {"description": "없는 메모, 다른 팬의 메모"}})
def delete_memo(memo_number: int, user: UserDep, connection: ConnectionDep) -> None:
    """내 메모를 지웁니다."""
    if not memo_service.delete_memo(connection, user["user_number"], memo_number):
        raise HTTPException(status_code=404, detail=f"{memo_number}번 메모를 찾을 수 없습니다.")
