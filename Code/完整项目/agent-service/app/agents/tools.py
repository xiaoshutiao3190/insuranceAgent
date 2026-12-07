from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from langchain.tools import ToolRuntime, tool
from langgraph.types import interrupt
from fastapi.encoders import jsonable_encoder

from app.infra.database import AsyncSessionFactory
from app.modules.insurance_plan.schemas import (
    InsurancePlanConfirmation,
    InsurancePlanCreate,
    InsurancePlanItemCreate,
)
from app.modules.insurance_plan.service import InsurancePlanService
from app.modules.product.models import Product
from app.modules.product.service import ProductService


@tool
async def query_candidate_products(
    categories: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5
):
    """
    根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。

    Args:
        categories: 产品分类列表，可选值为 medical、critical_illness、life、accident。
        premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品。
        limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5。
    """

    async with AsyncSessionFactory() as session:
        # 1.初始化Service
        service = ProductService(session)
        # 2.调用Service，得到候选产品
        products: list[Product] = await service.list_candidates(
            categories,
            premium_min,
            limit_per_category
        )
        # 3.返回给AI，最好把Product处理成json返回，json就是字符串
        return jsonable_encoder(products)

@tool
async def retrieve_insurance_clause(
    query: str,
    k: int,
    product_id: int
):
    """查询指定保险产品的条款内容。

    Args:
        query: 需要从保险条款中查询的问题。
        k: 返回的文档的数量
        product_id: 保险产品ID。
    """

    # 1.导入Retriever
    from app.rag import retriever
    from app.rag.models import ParentChunk

    # 2.检索
    chunks: list[ParentChunk] = await retriever.retrieve(query, k, product_id)

    # 3.把查询到的ParentChunk变成字符串
    results = [
        f"section_path: {chunk.section_path}\n content:{chunk.content}"
        for chunk in chunks
    ]

    return results


@tool(args_schema=InsurancePlanCreate)
async def save_insurance_plan(
    plan_name: str,
    items: list[InsurancePlanItemCreate],
    runtime: ToolRuntime,
    summary: str | None = None,
    insured_profile: dict | None = None,
):
    """展示保险方案供用户确认，确认后保存。

    先查询候选产品，再使用查询结果中的真实产品 ID 组装方案。每款产品只添加一次。
    """
    plan = InsurancePlanCreate(
        plan_name=plan_name,
        items=items,
        summary=summary,
        insured_profile=insured_profile or {},
    )
    async with AsyncSessionFactory() as session:
        preview = await InsurancePlanService(session).preview(plan)
    if preview is None:
        return {"status": "invalid_product", "message": "方案中的产品不存在，请重新查询候选产品。"}

    confirmation = InsurancePlanConfirmation(plan=preview)
    decision = interrupt(confirmation.model_dump(mode="json"))
    if decision["action"] == "reject":
        return {"status": "rejected", "reason": decision.get("reject_reason")}

    config = runtime.config["configurable"]
    plan_id = uuid5(NAMESPACE_URL, f"insurance-plan:{config['thread_id']}:{runtime.tool_call_id}")
    async with AsyncSessionFactory() as session:
        await InsurancePlanService(session).add(plan_id, config["user_id"], plan)
    return {"status": "saved", "plan_id": str(plan_id), "plan_name": plan.plan_name}
