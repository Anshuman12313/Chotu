from datetime import datetime
from uuid import UUID
from pydantic import BaseModel,ConfigDict,Field

class StockMovementCreate(BaseModel):
    product_id:UUID
    quantity:int
    movement_type:str=Field(
        min_length=1,
        max_length=30
    )
    note:str|None=Field(
        default=None,
        max_length=255
    )

class StockMovementResponse(BaseModel):
    id:UUID
    product_id:UUID
    quantity:int
    movement_type:str
    note:str|None
    created_at:datetime
    model_config=ConfigDict(from_attributes=True)


class InventoryItemResponse(BaseModel):
    product_id: UUID
    product_name: str
    stock_quantity: int