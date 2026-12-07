from collections.abc import AsyncIterator
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import APIRouter, Depends, Request, Header
from fastapi.sse import EventSourceResponse, ServerSentEvent
from app.infra.database import get_session
from .schema import ChatRequest
from .service import ChatService

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])


def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session, scope="function"),
):
    # 1.创建ChatService
    agent = request.app.state.agent
    return ChatService(session, agent)

# sse两步走：
# 1.响应类型response_class=EventSourceResponse，标记响应格式是event_stream格式
# 2.返回值必须用ServerSentEvent包装

async def prepare_chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service),
):
    return await service.chat_stream(user_id, request)


@router.post("", response_class=EventSourceResponse)
async def chat(stream: Annotated[AsyncIterator[ServerSentEvent], Depends(prepare_chat)]):
    async for sse in stream:
        yield sse

