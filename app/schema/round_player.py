from app.model.player import PlayerRole
from pydantic import BaseModel, ConfigDict
from typing import Any


class CreateRoundPlayer(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    round_id: int
    player_id: int
    role: PlayerRole
    drawing_data: dict[str, Any] | None = None
    guess: str | None = None
    prompt: str | None = None
    sid:str |None=None
