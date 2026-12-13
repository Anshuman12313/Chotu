
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime

class SaleItemCreate(BaseModel):
    product_id: UUID
    quantity: Decimal = Field(gt=0)


class SaleCreate(BaseModel):
    items: list[SaleItemCreate] = Field(min_length=1)
    payment_method: Literal["cash", "upi", "card", "other"]


class SaleItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    product_name: str
    quantity: Decimal
    unit_price: Decimal
    gst_rate: Decimal
    total_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class SaleResponse(BaseModel):
    id: UUID
    shop_id: UUID
    invoice_number: str
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    payment_method: str
    created_at: datetime
    items:list[SaleItemResponse]

    model_config = ConfigDict(from_attributes=True)
