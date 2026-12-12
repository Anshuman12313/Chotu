import uuid
from sqlalchemy import(
    CheckConstraint,
    ForeignKey,
    Integer,
    String
)
#this model will store detail about stock movement you can also say taransaction history
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy.sql import func
from sqlalchemy import DateTime

from app.database.base import Base

class StockMovement(Base):
    __tablename__="stock_movements"
    __table_args__=(
        CheckConstraint(
            "quantity!=0",
            name="check_stock_movement_quantity_nonzero",
        ),
    )
    id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    product_id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        default=uuid.uuid4
    )
    quantity:Mapped[int]=mapped_column(
        Integer,
        nullable=False,
    )
    movement_type:Mapped[str]=mapped_column(
        String(30),
        nullable=False,
    )
    note:Mapped[str|None]=mapped_column(
        String(255),
        nullable=True
    )
    created_at:Mapped[DateTime]=mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

 
