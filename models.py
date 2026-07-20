from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Boolean
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Order(Base):
    __tablename__ = "orders"
    order_id   = Column(String, primary_key=True, index=True)
    product_id = Column(Integer, nullable=False)
    qty        = Column(Integer, nullable=False)
    amount     = Column(Float, nullable=False)
    status     = Column(String, default="PENDING", index=True)
    reason     = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Product(Base):
    __tablename__ = "products"
    id         = Column(String, primary_key=True, index=True)
    name       = Column(String, nullable=False)
    qty        = Column(Integer, nullable=False)
    amount     = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return self.name


class OutboxEvent(Base):
    __tablename__ = "outbox"
    id         = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String, nullable=False)
    payload    = Column(JSON, nullable=False)
    sent       = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)