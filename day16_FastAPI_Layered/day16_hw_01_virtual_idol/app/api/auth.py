"""API 계층: 회원 가입, 로그인, 내 정보 엔드포인트입니다."""

from typing import Any

from fastapi import APIRouter, HTTPException

from app.api.deps import UserDep
from app.api.schemas import LoginRequest, SignupRequest, Token, User
from app.core.deps import ConnectionDep
from app.services import auth_service

router = APIRouter(tags=["회원"])


@router.post("/signup", status_code=201, response_model=User, responses={409: {"description": "이미 있는 아이디"}})
def sign_up(request: SignupRequest, connection: ConnectionDep) -> dict[str, Any]:
    """팬으로 가입합니다."""
    user = auth_service.sign_up(connection, request.login_id, request.password, request.nickname)
    if user is None:
        raise HTTPException(status_code=409, detail="이미 있는 아이디입니다.")
    return user


@router.post("/login", responses={401: {"description": "아이디 또는 비밀번호가 틀림"}})
def login(request: LoginRequest, connection: ConnectionDep) -> Token:
    """로그인하고 토큰을 받습니다."""
    token = auth_service.login(connection, request.login_id, request.password)
    if token is None:
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀렸습니다.")
    return Token(token=token)


@router.get("/me", response_model=User, responses={401: {"description": "토큰이 없거나 틀리거나 만료됨"}})
def read_me(user: UserDep) -> dict[str, Any]:
    """내 닉네임과 역할을 돌려줍니다."""
    return user
