from enum import Enum
from app.model.player import PlayerRole
from pydantic import BaseModel, ConfigDict, Field


class Tool(str, Enum):
    PEN = "pen"
    ERASER = "eraser"


class DrawingData(BaseModel):
    id: str
    points: list[tuple[float, float, float]]
    color: str
    size: float
    tool: Tool


class FinalDrawingRequest(BaseModel):
    strokes: list[DrawingData] = []


class ProposeGuessRequest(BaseModel):
    code: str | None = Field(default=None, max_length=10)
    guess: str = Field(min_length=1, max_length=255)


class CreateRoundPlayer(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    round_id: int
    player_id: int
    role: PlayerRole
    drawing_data: list[DrawingData] | None = None
    guess: str | None = None
    prompt: str | None = None
    sid: str | None = None