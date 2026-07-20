import asyncio
import json
import logging
import aio_pika
from sqlalchemy import select
from session import AsyncSessionLocal
from models import OutboxEvent
from config import settings


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


async def publish_pending(channel):
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(OutboxEvent).where(OutboxEvent.sent == False).order_by(OutboxEvent.id)
        )
        events = result.scalars().all()

        exchange = await channel.get_exchange(settings.EXCHANGE_NAME)
        for event in events:
            message = aio_pika.Message(
                body=json.dumps({
                    "event_id": event.id, 
                    "event_type": event.event_type,
                    "payload": event.payload,
                }).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )
            await exchange.publish(message, routing_key=event.event_type)
            event.sent = True
            logger.info(f"[relay] yuborildi: {event.event_type} (id={event.id})")

        if events:
            await db.commit()


async def main():
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    await channel.declare_exchange(settings.EXCHANGE_NAME, type="topic", durable=True)

    logger.info("Relay ishga tushdi, outbox'ni kuzatyapti...")
    while True:
        try:
            await publish_pending(channel)
        except Exception as e:
            logger.error(f"[relay] xato: {e}")
        await asyncio.sleep(settings.POLL_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())