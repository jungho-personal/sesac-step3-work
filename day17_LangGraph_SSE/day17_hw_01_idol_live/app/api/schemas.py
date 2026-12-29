"""API 계층: 요청과 응답의 모양입니다."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints

ScheduleKind = Literal["라이브 방송", "팬미팅", "신곡 공개"]


def check_real_time(value: str) -> str:
    """2월 30일처럼 없는 날짜와 시각을 막습니다. ValueError 가 나면 FastAPI 가 422 로 답합니다."""
    datetime.fromisoformat(value)
    return value


# 2027-01-05T20:00 형식의 한국 시각. 자릿수까지 같아야 겹치는 일정을 찾을 수 있습니다
StartsAt = Annotated[
    str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$"), AfterValidator(check_real_time)
]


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


class ScheduleAdd(BaseModel):
    """매니저가 등록할 일정입니다."""

    idol_number: int
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
    kind: ScheduleKind
    starts_at: StartsAt


class SignupRequest(BaseModel):
    """회원 가입 요청입니다."""

    login_id: Annotated[str, Field(pattern=r"^[a-z0-9]{3,20}$")]
    password: Annotated[str, Field(min_length=8, max_length=50)]
    nickname: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]


class LoginRequest(BaseModel):
    """로그인 요청입니다."""

    login_id: Annotated[str, Field(min_length=1)]
    password: Annotated[str, Field(min_length=1)]


class Token(BaseModel):
    """로그인하면 받는 토큰입니다."""

    token: str


class User(BaseModel):
    """회원 정보입니다. 비밀번호 해시는 돌려주지 않습니다."""

    login_id: str
    nickname: str
    role: Literal["fan", "manager"]


class Memo(BaseModel):
    """아이돌이 팬에 대해 남긴 메모 하나입니다."""

    memo_number: int
    idol_number: int
    idol_name: str
    content: str
    created_at: str


class ChatRequest(BaseModel):
    """아이돌에게 보내는 말입니다."""

    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class ChatResponse(BaseModel):
    """아이돌의 답입니다. 사진이 없으면 photo_url 은 null 입니다."""

    answer: str
    photo_url: str | None


class Chat(BaseModel):
    """지난 대화의 메시지 하나입니다."""

    sender: Literal["user", "idol"]
    message: str
    photo_url: str | None
    created_at: str
