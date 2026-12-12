import uuid
#the abobve uuid is python module
#this model will store detail about the product 
from decimal import Decimal
from datetime import datetime,timezone as dt_timezone

from sqlalchemy import(
    String,
    DateTime,
    ForeignKey,
    Numeric,
    Boolean,
    Integer,
    UniqueConstraint,
    CheckConstraint
)

from sqlalchemy.dialects.postgresql import UUID
#the above UUID is sqlalchemy's dialects it is use to mark column datatype
from app.database.base import Base
from sqlalchemy.orm import Mapped,mapped_column
#sku stands stock keeping Unit which is a unique identifier provided to a product that will help the shop owner to identify them 
#differently
class Product(Base):
    __tablename__="products"
    __table_args__=(
        UniqueConstraint("shop_id","sku",name="uq_product_shop_sku"),
        CheckConstraint("purchase_price >=0 ",name="ck_product_purchase_price"),
        CheckConstraint("stock_quantity>=0",name="ck_product_stock"),
        CheckConstraint("low_stock_threshold>=0",name="ck_product_threshold"),
        CheckConstraint("gst_rate>=0 AND gst_rate <=100",name="ck_product_gst"),
        # there is names above because when error occur due to constraints you can easily identify of error is from here
    )

    id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    shop_id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        ForeignKey("shops.id"),
        nullable=False,
        index=True
    )
    name:Mapped[str]=mapped_column(
        String(150),
        nullable=False
    )
    sku:Mapped[str|None]=mapped_column(
        String(50),
        nullable=True
    )
    category:Mapped[str|None]=mapped_column(
        String(100),
        nullable=True
    )
    unit:Mapped[str]=mapped_column(
        String(20),
        default="piece",
        nullable=False
    )
    purchase_price:Mapped[Decimal]=mapped_column(
        Numeric(12,2),
        nullable=False
    )
    selling_price:Mapped[Decimal]=mapped_column(
        Numeric(12,2),
        nullable=False
    )
    stock_quantity:Mapped[Decimal]=mapped_column(
        Numeric(12,3),
        default=0,
        nullable=False
    )
    low_stock_threshold:Mapped[Decimal]=mapped_column(
        Numeric(12,3),
        default=3,
        nullable=False
    )
    gst_rate:Mapped[Decimal]=mapped_column(
        Numeric(5,2),
        default=0,
        nullable=False
    )
    is_active:Mapped[bool]=mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(dt_timezone.utc),
        nullable=False
    )
    updated_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(dt_timezone.utc),
        onupdate=lambda:datetime.now(dt_timezone.utc),
        nullable=False
    )
    low_stock_threshold: Mapped[int] = mapped_column(
    Integer,
    nullable=False,
    default=10,
    server_default="10",
    )
