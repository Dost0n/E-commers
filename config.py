import os
from dotenv import load_dotenv

from pathlib import Path


env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)


class Settings:

    DATABASE_URL = "sqlite+aiosqlite:///./order.db"
    RABBITMQ_URL = "amqp://guest:guest@localhost:5672/"
    EXCHANGE_NAME = "order_events"
    QUEUE_NAME = "notifications"
    POLL_INTERVAL = 2
    
settings = Settings()
