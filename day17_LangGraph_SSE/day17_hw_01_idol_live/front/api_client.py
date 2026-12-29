"""API 서버에 요청을 보내는 함수들입니다. 화면은 app/ 의 코드를 쓰지 않고 이 파일로만 데이터를 주고받습니다."""

import json
from collections.abc import Iterator
from typing import Any

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"
CHAT_TIMEOUT = 240  # 사진을 그리는 대화는 오래 걸려 4분까지 기다립니다


def log_out(notice: str | None = None) -> None:
    """토큰과 화면에 남은 값을 모두 지웁니다. notice 는 로그인 화면에 보여 줄 안내입니다."""
    st.session_state.clear()
    st.session_state.notice = notice


def login_headers() -> dict[str, str]:
    """로그인했으면 토큰을 담은 요청 헤더를 만듭니다."""
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def stop_disconnected() -> None:
    """API 서버를 켜라고 안내하고 화면 실행을 멈춥니다."""
    st.error("API 서버에 연결하지 못했습니다. 다른 터미널에서 `uv run uvicorn app.main:app` 으로 서버를 켜 주세요.")
    st.stop()


def check_login(response: httpx.Response) -> None:
    """토큰이 만료되었으면 로그아웃하고 로그인 화면으로 보냅니다."""
    if response.status_code == 401 and st.session_state.get("token"):  # 로그인할 때의 401 은 토큰이 없어 여기에 걸리지 않습니다
        log_out("로그인한 지 오래되어 로그아웃했습니다. 다시 로그인해 주세요.")
        st.rerun()


def send(method: str, path: str, **options: Any) -> httpx.Response:
    """토큰을 넣어 요청을 보냅니다. 서버가 꺼져 있거나 토큰이 만료되었으면 안내하고 화면 실행을 멈춥니다."""
    try:
        response = httpx.request(method, f"{API_URL}{path}", headers=login_headers(), timeout=10, **options)
    except httpx.TimeoutException:
        st.error("API 서버의 답이 너무 늦습니다. 잠시 뒤 화면을 새로 고쳐 주세요.")
        st.stop()
    except httpx.TransportError:
        stop_disconnected()
    check_login(response)
    return response


def error_text(response: httpx.Response) -> str:
    """오류 응답에서 화면에 보여 줄 글을 꺼냅니다. 422 의 detail 은 목록이라 정한 글로 바꿉니다."""
    if response.status_code == 422:
        return "입력한 값이 비었거나 형식이 맞지 않습니다."
    try:
        return response.json()["detail"]
    except ValueError:  # 500 처럼 JSON 이 아닌 응답
        return "서버에 문제가 생겼습니다. 잠시 뒤 다시 해 주세요."


def image_url(path: str) -> str:
    """응답의 사진 주소 앞에 서버 주소를 붙입니다."""
    return f"{API_URL}{path}"


def sign_up(login_id: str, password: str, nickname: str) -> httpx.Response:
    return send("POST", "/signup", json={"login_id": login_id, "password": password, "nickname": nickname})


def log_in(login_id: str, password: str) -> httpx.Response:
    return send("POST", "/login", json={"login_id": login_id, "password": password})


def read_me() -> dict[str, Any]:
    return send("GET", "/me").json()


def read_idols() -> list[dict[str, Any]]:
    return send("GET", "/idols").json()


def read_schedules(idol_number: int | None = None, month: str | None = None) -> list[dict[str, Any]]:
    params = {"idol_number": idol_number, "month": month}
    return send("GET", "/schedules", params={key: value for key, value in params.items() if value is not None}).json()


def add_schedule(idol_number: int, title: str, kind: str, starts_at: str) -> httpx.Response:
    body = {"idol_number": idol_number, "title": title, "kind": kind, "starts_at": starts_at}
    return send("POST", "/manager/schedules", json=body)


def read_chats(idol_number: int) -> list[dict[str, Any]]:
    return send("GET", f"/idols/{idol_number}/chats").json()


def stream_message(idol_number: int, message: str) -> Iterator[tuple[str, dict[str, Any]]]:
    """말을 보내고, 받은 이벤트의 (이름, 내용) 을 차례로 돌려줍니다. 거절된 요청이면 error 하나를 돌려줍니다."""
    url = f"{API_URL}/idols/{idol_number}/chats/stream"
    try:
        # httpx.stream: 응답이 끝나기를 기다리지 않고, 받은 줄부터 차례로 읽게 합니다
        with httpx.stream("POST", url, headers=login_headers(), json={"message": message}, timeout=CHAT_TIMEOUT) as response:
            check_login(response)
            if response.status_code != 200:
                response.read()
                yield "error", {"text": error_text(response)}
                return
            name = ""
            for line in response.iter_lines():
                if line.startswith("event: "):
                    name = line.removeprefix("event: ")
                elif line.startswith("data: "):
                    yield name, json.loads(line.removeprefix("data: "))
    except (httpx.ConnectError, httpx.ConnectTimeout):
        stop_disconnected()
    except httpx.TransportError:  # 답을 받다가 끊겼습니다. done 이 없어 화면이 다시 보내기를 보여 줍니다
        return


def read_memos() -> list[dict[str, Any]]:
    return send("GET", "/memos").json()


def delete_memo(memo_number: int) -> httpx.Response:
    return send("DELETE", f"/memos/{memo_number}")
