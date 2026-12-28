"""API 계층: 매니저 엔드포인트입니다. 매니저 계정만 쓸 수 있습니다."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_manager
from app.api.schemas import Schedule, ScheduleAdd
from app.core.deps import ConnectionDep
from app.services import idol_service, schedule_service

router = APIRouter(
    prefix="/manager",
    tags=["매니저"],
    dependencies=[Depends(require_manager)],  # 이 묶음의 모든 주소에서 매니저인지 확인합니다
    responses={401: {"description": "토큰이 없거나 틀리거나 만료됨"}, 403: {"description": "매니저가 아님"}},
)


@router.post(
    "/schedules",
    status_code=201,
    response_model=Schedule,
    responses={404: {"description": "없는 아이돌"}, 409: {"description": "그 아이돌의 같은 시각에 이미 일정이 있음"}},
)
def add_schedule(request: ScheduleAdd, connection: ConnectionDep) -> dict[str, Any]:
    """일정을 등록합니다."""
    if idol_service.read_idol(connection, request.idol_number) is None:
        raise HTTPException(status_code=404, detail=f"{request.idol_number}번 아이돌을 찾을 수 없습니다.")
    schedule = schedule_service.add_schedule(connection, request.idol_number, request.title, request.kind, request.starts_at)
    if schedule is None:
        raise HTTPException(status_code=409, detail="그 아이돌의 같은 시각에 이미 일정이 있습니다.")
    return schedule
