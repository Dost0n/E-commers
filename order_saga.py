import logging
import payment_service
import inventory_service
from session import AsyncSessionLocal
from models import Order, OutboxEvent
from sqlalchemy import select


logger = logging.getLogger(__name__)


async def _update_status(order_id: str, status: str, reason: str = None):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Order).where(Order.order_id == order_id))
        order = result.scalar_one_or_none()
        if order:
            order.status = status
            if reason:
                order.reason = reason
            await db.commit()


async def _confirm_with_event(order_id: str, product_id: str, qty: int, amount: float):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Order).where(Order.order_id == order_id))
        order = result.scalar_one_or_none()
        order.status = "CONFIRMED"
        event = OutboxEvent(
            event_type="OrderConfirmed",
            payload={"order_id": order_id, "product_id": product_id, "qty": qty, "amount": amount},
        )
        db.add(event)
        await db.commit()


async def _cencel_with_event(order_id: str, product_id: str, qty: int, amount: float, reason):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Order).where(Order.order_id == order_id))
        order = result.scalar_one_or_none()
        order.status = "CANCELLED"
        event = OutboxEvent(
            event_type="OrderCancelled",
            payload={"order_id": order_id, "product_id": product_id, "reason":reason, "qty": qty, "amount": amount},
        )
        db.add(event)
        await db.commit()


async def run_order_saga(order_id, product_id, qty, amount):
    compensations = []
    try:
        await payment_service.charge(order_id, amount)
        compensations.append(lambda: payment_service.refund(order_id))
        await _update_status(order_id, "PAYMENT_DONE")

        await inventory_service.reserve(product_id, qty)
        compensations.append(lambda: inventory_service.release(product_id, qty))

        await _confirm_with_event(order_id, product_id, qty, amount)

        logger.info(f"[saga] {order_id}: TASDIQLANDI")
        return {"status": "confirmed", "order_id": order_id}

    except Exception as e:
        await _cencel_with_event(order_id, product_id, qty, amount, str(e))
        return {"status": "cancelled", "order_id": order_id}