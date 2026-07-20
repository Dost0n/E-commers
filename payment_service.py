import logging
from models import Order, Product
from session import AsyncSessionLocal
from sqlalchemy import select


logger = logging.getLogger(__name__)


_charges: dict[str, float] = {}


async def charge(order_id: str, amount: float) -> None:
    if amount > 1000:
        raise ValueError(f"To'lov rad etildi: ${amount} juda katta")
    logger.info(f"[payment] {order_id}: ${amount} olindi")
    _charges[order_id] = amount


async def refund(order_id: str) -> None:
    amount = _charges.pop(order_id, 0)
    logger.info(f"[payment] {order_id}: ${amount} QAYTARILDI (refund)")