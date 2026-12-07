from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product

from .models import InsurancePlan, InsurancePlanItem


class InsurancePlanRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_products(self, product_ids: list[int]):
        products = await self.session.scalars(select(Product).where(Product.id.in_(product_ids)))
        return products.all()

    async def add(self, plan_id: UUID, user_id: int, values: dict) -> bool:
        # 同一次工具调用恢复重试时，复用已保存的方案。
        statement = (
            insert(InsurancePlan)
            .values(id=plan_id, user_id=user_id, **values)
            .on_conflict_do_nothing(index_elements=[InsurancePlan.id])
            .returning(InsurancePlan.id)
        )
        return await self.session.scalar(statement) is not None

    async def add_items(self, items: list[InsurancePlanItem]):
        self.session.add_all(items)
