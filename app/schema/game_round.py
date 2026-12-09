from pydantic import BaseModel
from datetime import datetime, timezone


class CreateGameRound(BaseModel):
    room_id: int
    sentence: str | None = None
    round_ends_at: datetime
