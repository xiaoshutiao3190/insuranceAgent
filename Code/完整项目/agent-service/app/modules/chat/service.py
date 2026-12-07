from fastapi import HTTPException
from fastapi.sse import ServerSentEvent
from langchain.messages import HumanMessage
from langchain_core.messages import AIMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_thread.repository import ChatThreadRepository
from app.modules.chat_thread.exceptions import ChatThreadNotFound
from app.modules.insurance_plan.schemas import InsurancePlanInterrupt
from .schema import ChatRequest


class ChatService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.agent = agent
        self.repository = ChatThreadRepository(session)

    async def chat_stream(self, user_id: int, request: ChatRequest):
        """实现Agent流式对话的函数"""

        # 1.校验，判断当前thread_id是否属于当前用户
        chat_thread = await self.repository.required_owner(user_id, request.thread_id)
        if not chat_thread:
            # 指定会话不属于当前用户
            raise ChatThreadNotFound()

        # 2.沿用当前会话的 checkpoint，用户 ID 由后端传给工具。
        config = {"configurable": {"thread_id": str(request.thread_id), "user_id": user_id}}
        snapshot = await self.agent.aget_state(config)
        if request.decision:
            decision = request.decision
            if not any(pending.id == decision.interrupt_id for pending in snapshot.interrupts):
                raise HTTPException(status_code=409, detail="方案确认已处理，请查看当前会话。")
            agent_input = Command(resume={decision.interrupt_id: decision.model_dump()})
        else:
            if snapshot.interrupts:
                raise HTTPException(status_code=409, detail="请先确认或取消当前待保存方案。")
            agent_input = {"messages": [HumanMessage(request.message)]}

        return self.stream_agent(agent_input, config)

    async def stream_agent(self, agent_input, config):
        # 3.调用Agent
        stream = await self.agent.astream_events(
            agent_input,
            config,
            version="v3"
        )

        # 4.返回结果
        async for event in stream:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.text, event="message")
                elif isinstance(data, dict) and data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")

        snapshot = await self.agent.aget_state(config)
        pending = InsurancePlanInterrupt.from_snapshot(snapshot)
        if pending:
            yield ServerSentEvent(data=pending.model_dump(mode="json"), event="interrupt")
        yield ServerSentEvent(data="END", event="done")
