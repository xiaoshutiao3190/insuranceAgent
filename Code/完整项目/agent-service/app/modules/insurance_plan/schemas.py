from decimal import Decimal
from typing import Any, Literal

from langgraph.types import StateSnapshot
from pydantic import BaseModel, Field


class InsurancePlanItemCreate(BaseModel):
    """保险方案项"""

    product_id: int = Field(description="候选产品查询返回的产品 ID")
    priority: int = Field(default=1, ge=1)
    recommendation_reason: str | None = None
    annual_premium_budget: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)


class InsurancePlanCreate(BaseModel):
    """生成保险方案所需的参数"""

    plan_name: str = Field(min_length=1, max_length=120)
    summary: str | None = None
    insured_profile: dict[str, Any] = Field(default_factory=dict)
    items: list[InsurancePlanItemCreate] = Field(min_length=1)


class InsurancePlanItemPreview(InsurancePlanItemCreate):
    product_name: str
    category: str


class InsurancePlanPreview(InsurancePlanCreate):
    items: list[InsurancePlanItemPreview] = Field(min_length=1)


class InsurancePlanConfirmation(BaseModel):
    plan: InsurancePlanPreview
    confirm_info: str = "请确认是否保存这份保险方案"
    action: list[Literal["approve", "reject"]] = Field(default_factory=lambda: ["approve", "reject"])


class InsurancePlanInterrupt(InsurancePlanConfirmation):
    interrupt_id: str

    @classmethod
    def from_snapshot(cls, snapshot: StateSnapshot):
        if snapshot.interrupts:
            pending = snapshot.interrupts[0]
            return cls(interrupt_id=pending.id, **pending.value)
        return None
