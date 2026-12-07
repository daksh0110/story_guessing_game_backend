from app.model.player import PlayerRole
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import ForeignKey, String, UniqueConstraint, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column
from typing import Any

from app.db.database import Base


class RoundPlayer(Base):
    __tablename__ = "round_players"

    __table_args__ = (
        UniqueConstraint(
            "round_id",
            "player_id",
            name="uq_round_player",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    round_id: Mapped[int] = mapped_column(
        ForeignKey("game_rounds.id", ondelete="CASCADE"),
        nullable=False,
    )

    player_id: Mapped[int] = mapped_column(
        ForeignKey("players.id", ondelete="CASCADE"),
        nullable=False,
    )

    role: Mapped[PlayerRole] = mapped_column(
        SQLEnum(PlayerRole, native_enum=False, length=20),
        nullable=False,
    )

    prompt: Mapped[str | None] = mapped_column(String(255), nullable=True)

    drawing_data: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    guess: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    voted_for_player_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
