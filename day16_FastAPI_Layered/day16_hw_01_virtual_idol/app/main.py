"""버추얼 아이돌 챗봇 API 의 시작 파일입니다.

실행: 이 과제 폴더에서 uv run uvicorn app.main:app
자동 문서: http://127.0.0.1:8000/docs
"""

import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import auth, idols, manager, memos, schedules
from app.core.config import PROFILES_DIR

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="버추얼 아이돌 챗봇")
app.include_router(auth.router)
app.include_router(idols.router)
app.include_router(schedules.router)
app.include_router(memos.router)
app.include_router(manager.router)

app.mount("/profiles", StaticFiles(directory=PROFILES_DIR))  # 아이돌 프로필 사진
