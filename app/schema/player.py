from datetime import datetime
from pydantic import BaseModel, Field
from app.model.player import PlayerRole


class PlayerData(BaseModel):
    id: int
    name: str
    room_id: int
    is_host: bool = False
    connected: bool = True
    sid: str | None = None
    created_at: datetime | None = None
    disconnected_at: datetime | None = None
    role: PlayerRole | None = None
    ready: bool = False

    class Config:
        from_attributes = True


class CreatePlayerRequest(BaseModel):
    name: str = Field(min_length=2, max_length=30)
    room_id: int | None = None
    room_code: str | None = None
    socket_id: str | None = None
    is_host: bool = False
    role: str | None = None


class AssociateSocketRequest(BaseModel):
    player_id: int
    socket_id: str
    room_code: str | None = None


class UpdatePlayerRoleRequest(BaseModel):
    role: PlayerRole
    ready: bool | None = None


class UpdatePlayerReadyRequest(BaseModel):
    ready: bool


class PlayerDetailsBySID(BaseModel):
    name: str
    room_id: int
    is_host: bool = False
    connected: bool = True
    sid: str | None = None
    role: PlayerRole | None = None
    ready: bool = False
    room_code: str | None = Field(default=None, max_length=10)
    player_id: int
