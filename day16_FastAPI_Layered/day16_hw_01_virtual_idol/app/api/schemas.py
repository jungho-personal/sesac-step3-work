"""API 계층: 요청과 응답의 모양입니다."""

from typing import Literal

from pydantic import BaseModel

ScheduleKind = Literal["라이브 방송", "팬미팅", "신곡 공개"]


class IdolSummary(BaseModel):
    """아이돌 목록의 한 명입니다."""

    idol_number: int
    name: str
    catchphrase: str
    image_url: str


class Idol(BaseModel):
    """아이돌 한 명의 프로필입니다."""

    idol_number: int
    name: str
    age: int
    personality: str
    speaking_style: str
    world: str
    look: str
    likes: list[str]
    catchphrase: str
    image_url: str


class Schedule(BaseModel):
    """일정 하나입니다."""

    schedule_number: int
    idol_number: int
    idol_name: str
    title: str
    kind: ScheduleKind
    starts_at: str  # 2027-01-05T20:00 형식의 한국 시각
