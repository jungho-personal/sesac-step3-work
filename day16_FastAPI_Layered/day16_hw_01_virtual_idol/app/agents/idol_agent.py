"""에이전트 계층: 도구 세 개를 가진 아이돌 에이전트를 만듭니다."""

import logging
from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ModelRequest, dynamic_prompt
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph

from app.agents.prompts import build_system_prompt
from app.agents.tools import ChatContext, find_my_schedules, remember_fan, send_photo

logger = logging.getLogger(__name__)

Agent = CompiledStateGraph[Any, Any, Any, Any]  # create_agent 가 돌려주는 에이전트의 타입
MODEL_CALL_LIMIT = 5  # 말 하나에 모델을 부르는 상한


@dynamic_prompt
def idol_prompt(request: ModelRequest) -> str:
    """모델을 부를 때마다 지금 대화하는 아이돌의 프롬프트를 넣습니다. 그래서 에이전트 하나로 모든 아이돌이 답합니다."""
    context = request.runtime.context
    return build_system_prompt(context.idol, context.memos, context.now)


def build_agent(llm: BaseChatModel) -> Agent:
    """모델과 도구로 에이전트를 만듭니다."""
    logger.info("에이전트를 만듭니다")
    return create_agent(
        llm,
        [find_my_schedules, remember_fan, send_photo],
        middleware=[
            idol_prompt,
            # error: 상한에 걸리면 안내 문장을 답으로 내보내지 않고 오류를 냅니다
            ModelCallLimitMiddleware(run_limit=MODEL_CALL_LIMIT, exit_behavior="error"),
        ],
        context_schema=ChatContext,
    )
