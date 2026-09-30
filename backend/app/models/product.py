from sqlalchemy import Column, Integer, String, Numeric, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    unit = Column(String, nullable=False)
    selling_price = Column(Numeric(10, 2), nullable=False)
    low_stock_threshold = Column(Integer, default=5)

    created_at = Column(DateTime(timezone=True), server_default=func.now())