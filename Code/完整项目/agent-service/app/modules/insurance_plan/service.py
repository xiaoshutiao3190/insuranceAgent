from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from .models import InsurancePlanItem
from .repository import InsurancePlanRepository
from .schemas import InsurancePlanCreate, InsurancePlanItemPreview, InsurancePlanPreview


class InsurancePlanService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = InsurancePlanRepository(session)

    async def preview(self, plan: InsurancePlanCreate) -> InsurancePlanPreview | None:
        products = await self.repository.list_products([item.product_id for item in plan.items])
        products_by_id = {product.id: product for product in products}
        if any(item.product_id not in products_by_id for item in plan.items):
            return None

        items = []
        for item in plan.items:
            product = products_by_id[item.product_id]
            items.append(InsurancePlanItemPreview(
                **item.model_dump(),
                product_name=product.name,
                category=product.category,
            ))

        return InsurancePlanPreview(**plan.model_dump(exclude={"items"}), items=items)

    async def add(self, plan_id: UUID, user_id: int, plan: InsurancePlanCreate) -> UUID:
        async with self.session.begin():
            created = await self.repository.add(plan_id, user_id, plan.model_dump(exclude={"items"}))
            if created:
                await self.repository.add_items([
                    InsurancePlanItem(plan_id=plan_id, **item.model_dump()) for item in plan.items
                ])
        return plan_id
