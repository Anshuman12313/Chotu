
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal


class ShopCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    phone: Optional[str] = Field(default=None, max_length=15)
    address: Optional[str] = None
    gst_number: Optional[str] = Field(default=None, max_length=15)
    preferred_language: Literal["en", "hi"] = "en"


class ShopUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=150
    )
    phone: Optional[str] = Field(default=None, max_length=15)
    address: Optional[str] = None
    gst_number: Optional[str] = Field(default=None, max_length=15)
    preferred_language: Optional[Literal["en", "hi"]] = None


class ShopResponse(BaseModel):
    id: UUID
    owner_id: UUID
    name: str
    phone: Optional[str]
    address: Optional[str]
    gst_number: Optional[str]
    preferred_language: str
    timezone_name: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
