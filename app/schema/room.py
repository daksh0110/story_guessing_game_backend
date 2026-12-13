from app.schema.round_player import CreateRoundPlayer
from app.model.round_player import RoundPlayer
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from app.schema.player import PlayerData
from app.model.player import PlayerRole
from app.model.room import RoomStatus


class RoomCodeMixin(BaseModel):
    code: str | None = Field(default=None, max_length=10)

    @field_validator("code")
    @classmethod
    def clean_code(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip().upper()
            if not v:
                raise ValueError("Room code cannot be empty")
        return v


class RoomCategory(str, Enum):
    COMEDY = "Comedy"
    FANTASY = "Fantasy"
    FAMILY_FRIENDLY = "Family Friendly"
    ADVENTURE = "Adventure"
    SCI_FI = "Sci-Fi"
    MYSTERY = "Mystery"
    ANIMALS = "Animals"
    SCHOOL = "School"
    OFFICE = "Office"
    RANDOM_CHAOS = "Random Chaos"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class RoomConfiguration(BaseModel):
    category: RoomCategory
    max_players: int = Field(ge=2, le=20)
    difficulty: Difficulty


class CreateRoomRequest(BaseModel):
    player_name: str = Field(min_length=2, max_length=30)
    configuration: RoomConfiguration
    socket_id: str | None = None
    role: PlayerRole | None = None


class JoinRoomRequest(BaseModel):
    player_name: str = Field(min_length=2, max_length=30)
    code: str
    socket_id: str | None = None
    role: PlayerRole | None = None


class LeaveRoomRequest(BaseModel):
    player_id: int


class UpdateSettingsRequest(BaseModel):
    category: RoomCategory | None = None
    difficulty: Difficulty | None = None
    max_players: int | None = Field(default=None, ge=2, le=20)
    code: str | None = Field(default=None, max_length=10)

    @field_validator("code")
    @classmethod
    def clean_code(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip().upper()

            if not v:
                raise ValueError("Room code cannot be empty")

        return v


class RoomData(BaseModel):
    id: int
    code: str
    configuration: RoomConfiguration
    players: list[PlayerData] = []
    current_player: PlayerData | None = None


class startGame(RoomCodeMixin):
    pass


class StartGameData(BaseModel):
    room_code: str
    status: RoomStatus
    round_time: datetime
    players_data: list[dict[str, PlayerRole | int | str | None]]


class StartGameResponseData(BaseModel):
    game: StartGameData
    round_players: list[CreateRoundPlayer]


class ChatScope(str, Enum):
    TEAM = "team"
    ROOM = "room"


class BroadCastMessage(RoomCodeMixin):
    id: str | None = None
    text: str
    scope: ChatScope = ChatScope.TEAM
