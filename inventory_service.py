import logging
from models import Order, Product
from session import AsyncSessionLocal
from sqlalchemy import select


logger = logging.getLogger(__name__)


async def reserve(product_id: str, qty: float) -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if product.qty < qty:
            raise ValueError(f"Zaxira yetarli emas: {product_id} ({product.qty} < {qty})")
        product.qty = product.qty - qty
        await db.commit()
        logger.info(f"[inventory] {product.name}: {qty} band qilindi (qoldi: {product.qty})")


async def release (product_id: str, qty: float) -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        product.qty = product.qty + qty
        await db.commit()
        logger.info(f"{product}: {qty} QAYTARILDI (release)")