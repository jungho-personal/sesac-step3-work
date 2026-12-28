"""공용: 폴더와 파일의 위치입니다."""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]  # app/core/config.py 에서 두 단계 위인 과제 폴더
DATA_DIR = PROJECT_DIR / "data"  # idols.json, schedules.json
PROFILES_DIR = DATA_DIR / "profiles"  # 아이돌 프로필 사진
DB_PATH = PROJECT_DIR / "idol.db"
