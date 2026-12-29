"""API 계층: 일정 조회 엔드포인트입니다. 로그인하지 않아도 볼 수 있습니다."""

from typing import Annotated, Any

from fastapi import APIRouter, Query

from app.api.schemas import Schedule
from app.core.deps import ConnectionDep
from app.services import schedule_service

router = APIRouter(prefix="/schedules", tags=["일정"])


@router.get("", response_model=list[Schedule])
def read_schedules(
    connection: ConnectionDep,
    idol_number: int | None = None,
    month: Annotated[str | None, Query(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$", description="2027-01 형식의 달")] = None,
) -> list[dict[str, Any]]:
    """일정을 시각이 빠른 차례로 돌려줍니다. 아이돌과 달로 골라 볼 수 있습니다."""
    return schedule_service.read_schedules(connection, idol_number, month)
