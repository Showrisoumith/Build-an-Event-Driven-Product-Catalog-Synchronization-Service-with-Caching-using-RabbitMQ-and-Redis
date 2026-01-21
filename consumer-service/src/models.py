from sqlalchemy import Column, String, Numeric, DateTime
from datetime import datetime
from database import Base


class ProductReadModel(Base):
    __tablename__ = "products_read_model"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow)


class ProcessedEvent(Base):
    __tablename__ = "processed_events"

    correlation_id = Column(String, primary_key=True, index=True)
    event_type = Column(String, nullable=False)
    processed_at = Column(DateTime, default=datetime.utcnow)
