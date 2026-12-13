from datetime import datetime
from sqlalchemy import ForeignKey, Integer, String,DateTime,Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from enum import Enum
from app.db.database import Base

class RoundStatus(str, Enum):
    WAITING = "waiting" 
    PLANNING = "planning"
    DRAWING = "drawing" 
    GUESSING = "guessing" 
    GALLERY = "gallery" 

class GameRound(Base):
    __tablename__ = "game_rounds"

    id: Mapped[int] = mapped_column(primary_key=True)

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    round_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[RoundStatus] = mapped_column(
        SQLEnum(RoundStatus,native_enum=False,length=20),
        default=RoundStatus.WAITING,
        nullable= False
    )
    
    sentence: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    round_ends_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    team_guess: Mapped[str | None] = mapped_column(String(255), nullable=True)