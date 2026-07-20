import logging
from fastapi import HTTPException, APIRouter
from uuid import uuid4
from order_saga import run_order_saga
from session import AsyncSessionLocal
from models import Order, Product
from sqlalchemy import select
from schemas import OrderRequest, ProductRequest


logging.basicConfig(level=logging.INFO)
api_router = APIRouter()


@api_router.post("/orders")
async def create_order(req: OrderRequest):
    order_id = uuid4().hex[:8]
    async with AsyncSessionLocal() as db:
        order = Order(order_id=order_id, product_id=req.product_id, qty=req.qty, amount=req.amount)
        db.add(order)
        await db.commit()
    result = await run_order_saga(order_id, req.product_id, req.qty, req.amount)
    return result


@api_router.get("/orders/{order_id}")
async def get_order(order_id: str):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Order).where(Order.order_id == order_id))
        order = result.scalar_one_or_none()
        if order is None:
            raise HTTPException(status_code=404, detail="Buyurtma topilmadi")
        return order


@api_router.post("/product")
async def create_product(req: ProductRequest):
    product_id = uuid4().hex[:8]
    async with AsyncSessionLocal() as db:
        product = Product(id=product_id, name=req.name, qty=req.qty, amount=req.amount)
        db.add(product)
        await db.commit()
        return product


@api_router.get("/products")
async def list_products():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Product))
        urls = result.scalars().all()
        return urls