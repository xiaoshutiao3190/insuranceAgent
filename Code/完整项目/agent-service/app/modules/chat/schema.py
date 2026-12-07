from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class ChatDecision(BaseModel):
    interrupt_id: str = Field(min_length=1)
    action: Literal["approve", "reject"]
    reject_reason: str | None = None


class ChatRequest(BaseModel):
    """基础对话请求"""

    thread_id: UUID
    message: str | None = Field(default=None, min_length=1)
    decision: ChatDecision | None = None

    @model_validator(mode="after")
    def check_input(self):
        if (self.message is None) == (self.decision is None):
            raise ValueError("请提交一条消息或一次方案确认")
        return self
