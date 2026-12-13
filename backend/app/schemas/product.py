
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict

from uuid import UUID
class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    sku: str = Field(min_length=1, max_length=50)
    category: str | None = Field(default=None, max_length=100)

    unit: str = Field(default="piece", max_length=20)

    purchase_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    selling_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    stock_quantity: Decimal = Field(default=0, ge=0, max_digits=12, decimal_places=3)

    low_stock_threshold: Decimal = Field(
        default=5,
        ge=0,
        max_digits=12,
        decimal_places=3
    )

    gst_rate: Decimal = Field(default=0, ge=0, le=100, max_digits=5, decimal_places=2)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    sku: str | None = Field(default=None, min_length=1, max_length=50)
    category: str | None = Field(default=None, max_length=100)
    unit: str | None = Field(default=None, max_length=20)

    purchase_price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    selling_price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)

    stock_quantity: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=3)
    low_stock_threshold: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=3)
    is_active: bool | None = None

    gst_rate: Decimal | None = Field(default=None, ge=0, le=100, max_digits=5, decimal_places=2)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    shop_id: UUID
    name: str
    sku: str | None
    category: str | None
    unit: str
    purchase_price: Decimal
    selling_price: Decimal
    stock_quantity: Decimal
    low_stock_threshold: Decimal
    gst_rate: Decimal
    is_active: bool
