"""공용: 폴더와 파일의 위치, 매니저 계정입니다."""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]  # app/core/config.py 에서 두 단계 위인 과제 폴더
DATA_DIR = PROJECT_DIR / "data"  # idols.json, schedules.json
PROFILES_DIR = DATA_DIR / "profiles"  # 아이돌 프로필 사진
DB_PATH = PROJECT_DIR / "idol.db"

# 서버가 켜질 때 만드는 매니저 계정. README 에서 정한 실습용 값입니다
MANAGER_LOGIN_ID = "manager"
MANAGER_PASSWORD = "manager1234"
MANAGER_NICKNAME = "매니저"
