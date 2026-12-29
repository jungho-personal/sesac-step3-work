"""공용: 폴더와 파일의 위치, 매니저 계정, API 키 설정입니다."""

from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

KST = ZoneInfo("Asia/Seoul")  # 한국 시각

PROJECT_DIR = Path(__file__).resolve().parents[2]  # app/core/config.py 에서 두 단계 위인 과제 폴더
DATA_DIR = PROJECT_DIR / "data"  # idols.json, schedules.json
PROFILES_DIR = DATA_DIR / "profiles"  # 아이돌 프로필 사진
PHOTOS_DIR = PROJECT_DIR / "photos"  # 팬에게 보낸 사진
DB_PATH = PROJECT_DIR / "idol.db"

# 서버가 켜질 때 만드는 매니저 계정. README 에서 정한 실습용 값입니다
MANAGER_LOGIN_ID = "manager"
MANAGER_PASSWORD = "manager1234"
MANAGER_NICKNAME = "매니저"


def find_env_file() -> Path | None:
    """과제 폴더에서 위로 올라가며 .env 를 찾습니다."""
    for folder in [PROJECT_DIR, *PROJECT_DIR.parents]:
        if (folder / ".env").exists():
            return folder / ".env"
    return None


class Settings(BaseSettings):
    """환경 변수나 .env 에서 읽는 설정입니다."""

    model_config = SettingsConfigDict(env_file=find_env_file(), env_file_encoding="utf-8", extra="ignore", env_ignore_empty=True)

    upstage_api_key: SecretStr | None = None  # UPSTAGE_API_KEY. SecretStr 는 출력하면 별표로 가려집니다
