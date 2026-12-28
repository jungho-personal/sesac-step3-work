"""에이전트 계층: Codex CLI 로 아이돌의 사진을 그려 photos 폴더에 저장합니다."""

import json
import logging
import os
import secrets
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from app.agents.prompts import build_photo_request
from app.core.config import PHOTOS_DIR, PROFILES_DIR

logger = logging.getLogger(__name__)

CODEX_MODEL = "gpt-6-luna"
CODEX_TIMEOUT = 180  # codex exec 한 번의 최대 실행 시간(초)
# 팬의 글에 속더라도 할 수 있는 일이 없게, 그림 그리기에 필요 없는 기능을 끕니다
DISABLED_FEATURES = ["shell_tool", "unified_exec", "apps", "plugins", "browser_use", "computer_use", "hooks"]


def build_command(codex: str, work_dir: str) -> list[str]:
    """codex exec 명령을 만듭니다. 팬의 글은 명령에 넣지 않고 표준 입력으로 보냅니다."""
    return [
        codex, "exec",
        "--skip-git-repo-check",
        "--ignore-user-config",  # 내 config.toml(연결한 MCP 서버 등)을 읽지 않습니다. 로그인 정보는 그대로 씁니다
        "-m", CODEX_MODEL,
        "-s", "read-only",
        "--no-subagents",
        *[option for feature in DISABLED_FEATURES for option in ("--disable", feature)],
        "-C", work_dir,  # 프로필 사진만 있는 임시 폴더. 과제 폴더의 파일을 볼 일이 없게 합니다
        "-i", "profile.png",  # 같은 인물로 그리도록 첨부하는 프로필 사진
        "--json",  # 진행 이벤트를 한 줄에 하나씩 JSON 으로 출력합니다
        "-",  # 요청은 표준 입력으로 보냅니다
    ]


def stop_codex(process: subprocess.Popen[str]) -> None:
    """시간 안에 끝나지 않은 codex 와 하위 프로그램을 모두 끝냅니다."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
    else:
        os.killpg(process.pid, signal.SIGKILL)
    process.communicate()


def find_thread_id(stdout: str) -> str | None:
    """codex exec --json 의 출력에서 스레드 ID 를 꺼냅니다. 만든 그림은 이 이름의 폴더에 있습니다."""
    for line in stdout.splitlines():
        if line.startswith("{"):
            event = json.loads(line)
            if event.get("type") == "thread.started":
                return event["thread_id"]
    return None


def draw_photo(idol: dict[str, Any], scene: str) -> str | None:
    """장면을 그려 저장하고 파일 이름을 돌려줍니다. 그리지 못하면 None 을 돌려줍니다."""
    codex = shutil.which("codex")
    if codex is None:
        logger.error("codex 명령을 찾지 못했습니다")
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work_dir:
        shutil.copyfile(PROFILES_DIR / idol["image"], Path(work_dir) / "profile.png")
        process = subprocess.Popen(
            build_command(codex, work_dir),
            cwd=work_dir,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace",
            start_new_session=(os.name != "nt"),
        )
        try:
            stdout, stderr = process.communicate(build_photo_request(idol, scene), timeout=CODEX_TIMEOUT)
        except subprocess.TimeoutExpired:
            stop_codex(process)
            logger.error("Codex 가 %s초 안에 그리지 못했습니다", CODEX_TIMEOUT)
            return None
    thread_id = find_thread_id(stdout)
    if process.returncode != 0 or thread_id is None:
        logger.error("codex exec 가 실패했습니다(종료 코드 %s): %s", process.returncode, stderr[-300:])
        return None
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    images = sorted((codex_home / "generated_images" / thread_id).glob("*.png"), key=lambda path: path.stat().st_mtime)
    if not images:
        logger.error("Codex 가 그림을 만들지 않았습니다")
        return None
    file_name = f"{secrets.token_hex(16)}.png"  # 짐작할 수 없는 이름
    shutil.copyfile(images[-1], PHOTOS_DIR / file_name)
    return file_name
