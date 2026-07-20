import asyncio
import json
import logging
import aio_pika
from config import settings
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


_processed_events: set[int] = set()


async def handle_event(body: dict):
    event_id = body["event_id"]
    event_type = body["event_type"]
    payload = body["payload"]

    if event_id in _processed_events:
        logger.info(f"[notif] o'tkazildi (takror): event {event_id}")
        return

    order_id = payload["order_id"]
    if event_type == "OrderConfirmed":
        logger.info(f"[notif] ✉  Mijozga: buyurtma {order_id} TASDIQLANDI")
    elif event_type == "OrderCancelled":
        logger.info(f"[notif] ✉  Mijozga: buyurtma {order_id} BEKOR QILINDI")

    _processed_events.add(event_id)


async def main():
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)

    exchange = await channel.declare_exchange(settings.EXCHANGE_NAME, type="topic", durable=True)
    queue = await channel.declare_queue(settings.QUEUE_NAME, durable=True)

    await queue.bind(exchange, routing_key="OrderConfirmed")
    await queue.bind(exchange, routing_key="OrderCancelled")

    logger.info("Notification service ishga tushdi, event kutyapti...")
    async with queue.iterator() as messages:
        async for message in messages:
            async with message.process():
                body = json.loads(message.body.decode())
                await handle_event(body)


if __name__ == "__main__":
    asyncio.run(main())