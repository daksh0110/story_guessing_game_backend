from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String,Enum as SQLEnum
from typing import Any
from enum import Enum
from sqlalchemy.dialects.postgresql import JSONB

class RoomStatus(str, Enum):
    LOBBY = "lobby"
    PLANNING = "planning"
    DRAWING = "drawing"
    GALLERY = "gallery"
    GUESSING = "guessing"

class Room(Base):
    __tablename__="rooms"
    id: Mapped[int] = mapped_column(primary_key=True)
    code:Mapped[str] = mapped_column(String(30), nullable=False,unique=True,)
    configuration: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )
    status: Mapped[RoomStatus] = mapped_column(
        SQLEnum(RoomStatus, native_enum=False, length=20),
        default=RoomStatus.LOBBY,
        nullable=False,
    )

