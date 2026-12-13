
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class StockMovementCreate(BaseModel):
    product_id: UUID

    quantity: Decimal = Field(
        allow_inf_nan=False,
        description="Positive for purchases, negative for sales and damage",
    )

    movement_type: str = Field(
        min_length=1,
        max_length=30
    )

    note: str | None = Field(
        default=None,
        max_length=255
    )


class StockMovementResponse(BaseModel):
    id: UUID
    product_id: UUID
    quantity: Decimal
    movement_type: str
    note: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InventoryItemResponse(BaseModel):
    product_id: UUID
    product_name: str
    stock_quantity: Decimal

    model_config = ConfigDict(from_attributes=True)
