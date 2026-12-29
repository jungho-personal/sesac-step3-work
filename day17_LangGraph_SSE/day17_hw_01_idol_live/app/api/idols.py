"""API 계층: 아이돌 엔드포인트입니다. 로그인하지 않아도 볼 수 있습니다."""

from typing import Any

from fastapi import APIRouter, HTTPException

from app.api.schemas import Idol, IdolSummary
from app.core.deps import ConnectionDep
from app.services import idol_service

router = APIRouter(prefix="/idols", tags=["아이돌"])


@router.get("", response_model=list[IdolSummary])
def read_idols(connection: ConnectionDep) -> list[dict[str, Any]]:
    """아이돌 목록을 돌려줍니다."""
    return idol_service.read_idols(connection)


@router.get("/{idol_number}", response_model=Idol, responses={404: {"description": "없는 아이돌"}})
def read_idol(idol_number: int, connection: ConnectionDep) -> dict[str, Any]:
    """아이돌 한 명의 프로필과 사진 주소를 돌려줍니다."""
    idol = idol_service.read_idol(connection, idol_number)
    if idol is None:
        raise HTTPException(status_code=404, detail=f"{idol_number}번 아이돌을 찾을 수 없습니다.")
    return idol
