"""API 계층의 의존성입니다. 로그인한 회원과 매니저인지를 확인합니다."""

from typing import Annotated, Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.deps import ConnectionDep
from app.services import auth_service

# HTTPBearer: 요청 헤더 "Authorization: Bearer 토큰" 에서 토큰을 꺼냅니다. 없으면 None 을 넘겨주고, 401 은 get_user 가 보냅니다
bearer = HTTPBearer(auto_error=False)


def get_user(
    connection: ConnectionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> dict[str, Any]:
    """토큰으로 회원을 찾습니다. 토큰이 없거나 틀리거나 만료되었으면 401 로 답합니다."""
    user = auth_service.find_user(connection, credentials.credentials) if credentials else None
    if user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    return user


# UserDep: 인자의 형식으로 적은 엔드포인트는 로그인한 회원만 쓸 수 있습니다
UserDep = Annotated[dict[str, Any], Depends(get_user)]


def require_manager(user: UserDep) -> None:
    """회원의 역할이 매니저가 아니면 403 으로 답합니다."""
    if user["role"] != "manager":
        raise HTTPException(status_code=403, detail="매니저만 쓸 수 있습니다.")
