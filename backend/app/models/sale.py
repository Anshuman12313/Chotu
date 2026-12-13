
import uuid
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Numeric,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column,relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.sale_item import SaleItem
from app.database.base import Base


class Sale(Base):
    __tablename__ = "sales"

    __table_args__ = (
        UniqueConstraint(
            "shop_id",
            "invoice_number",
            name="uq_sale_shop_invoice"
        ),
        CheckConstraint(
            "subtotal >= 0",
            name="ck_sale_subtotal"
        ),
        CheckConstraint(
            "tax_amount >= 0",
            name="ck_sale_tax"
        ),
        CheckConstraint(
            "total_amount >= 0",
            name="ck_sale_total"
        ),
        CheckConstraint(
            "payment_method IN ('cash', 'upi', 'card', 'other')",
            name="ck_sale_payment_method"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    shop_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("shops.id"),
        nullable=False,
        index=True
    )

    invoice_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(dt_timezone.utc),
        nullable=False
    )
    items: Mapped[list["SaleItem"]] = relationship(
    back_populates="sale",
    cascade="all, delete-orphan",
     )
