import uuid
from datetime import datetime,timezone
from sqlalchemy import String,DateTime,ForeignKey,Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped,mapped_column
from app.database.base import Base


class Shop(Base):
    __tablename__="shops"
    id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    owner_id:Mapped[uuid.UUID]=mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )
    name:Mapped[str]=mapped_column(
        String(150),
        nullable=False
    )
    phone:Mapped[str|None]=mapped_column(
        String(15),
        nullable=True
    )
    address:Mapped[str|None]=mapped_column(
        String(15),
        nullable=True
    )
    preferred_language:Mapped[str]=mapped_column(
        String(2),
        default="en",
        nullable=False
    )
    timezone:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(timezone.utc),
        nullable=False
    )
    updated_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(timezone.utc),
        onupdate=lambda:datetime.now(timezone.utc),
        nullable=False
    )