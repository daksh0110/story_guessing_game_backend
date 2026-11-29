import secrets
import string
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from app.model.room import Room
from app.model.player import Player,PlayerRole
import app.schema.room as room_schema
from app.schema.player import PlayerData


def normalize_role(role: str | PlayerRole | None, default: PlayerRole = PlayerRole.GUESSERS) -> PlayerRole:
    if not role:
        return default
    if isinstance(role, PlayerRole):
        return role
    val = str(role).strip().lower()
    if val in ("artists", "artist", "drawer"):
        return PlayerRole.ARTISTS
    if val in ("guessers", "guesser"):
        return PlayerRole.GUESSERS
    return default


def build_player_data(player: Player, config: dict | None = None) -> PlayerData:
    """Construct PlayerData directly from the Player model columns."""
    role_val = normalize_role(player.role)

    return PlayerData(
        id=player.id,
        name=player.name,
        room_id=player.room_id,
        is_host=player.is_host,
        connected=player.connected,
        sid=player.sid,
        created_at=player.created_at,
        disconnected_at=player.disconnected_at,
        role=role_val,
        ready=player.ready,
    )

def generate_room_code(length: int = 4) -> str:
    """Generate a code players can use to join a room."""
    characters = string.ascii_uppercase + string.digits
    return "".join(
        secrets.choice(characters)
        for _ in range(length)
    )


def create_room(
    db: Session,
    room_data: room_schema.CreateRoomRequest,
) -> tuple[Room, Player, list[Player]]:
    """Create a room and its host player, associating socket ID if provided."""
    config = room_data.configuration.model_dump(mode="json")
    room = Room(
        code=generate_room_code(),
        configuration=config,
    )

    try:
        db.add(room)
        db.flush()
        assigned_role = normalize_role(room_data.role, PlayerRole.ARTISTS)
        host = Player(
            name=room_data.player_name,
            room_id=room.id,
            is_host=True,
            sid=room_data.socket_id,
            connected=True,
            role=PlayerRole(assigned_role),
            ready=False
        )

        db.add(host)
        db.commit()
        db.refresh(room)
        db.refresh(host)

        return room, host, [host]

    except Exception:
        db.rollback()
        raise


def join_room(
    db: Session,
    data: room_schema.JoinRoomRequest,
) -> tuple[Room, Player, list[Player]]:
    """Join an existing room and create the player, associating socket ID if provided."""
    try:
        room = (
            db.query(Room)
            .filter(Room.code == data.code.strip().upper())
            .first()
        )

        if room is None:
            raise ValueError("Room not found")

        player_count = (
            db.query(Player)
            .filter(Player.room_id == room.id)
            .count()
        )

        max_players = room.configuration.get("max_players", 20)
        if player_count >= max_players:
            raise ValueError("Room is full")

        # Auto-balance: if more guessers than artists, make drawer/artist
        if data.role:
            assigned_role = normalize_role(data.role)
        else:      
            existing_player=db.query(Player).filter(Player.room_id ==room.id).all()
            artist_count = 0
            guesser_count = 0
            for p in existing_player:
                if p.role == PlayerRole.GUESSERS:
                    guesser_count+=1
                else:
                    artist_count+=1
            assigned_role = PlayerRole.ARTISTS if artist_count <= guesser_count else PlayerRole.GUESSERS
        player = Player(
            name=data.player_name,
            room_id=room.id,
            is_host=False,
            sid=data.socket_id,
            connected=True,
            role=PlayerRole(assigned_role),
            ready=False,
        )
        db.add(player)
        db.commit()
        db.refresh(player)
        db.refresh(room)

        all_players = (
            db.query(Player)
            .filter(Player.room_id == room.id)
            .all()
        )

        return room, player, all_players

    except Exception:
        db.rollback()
        raise


def update_room_settings(
    db: Session,
    code: str,
    settings_data: room_schema.UpdateSettingsRequest,
) -> tuple[Room, list[Player]]:
    """Update settings for a room (category, difficulty, max_players)."""
    room = get_room_by_code(db, code)
    if not room:
        raise ValueError("Room not found")

    config = dict(room.configuration or {})
    if settings_data.category is not None:
        val = settings_data.category.value if hasattr(settings_data.category, "value") else str(settings_data.category)
        config["category"] = val
    if settings_data.difficulty is not None:
        val = settings_data.difficulty.value if hasattr(settings_data.difficulty, "value") else str(settings_data.difficulty)
        config["difficulty"] = val
    if settings_data.max_players is not None:
        config["max_players"] = settings_data.max_players

    room.configuration = config
    flag_modified(room, "configuration")
    db.commit()
    db.refresh(room)

    players = db.query(Player).filter(Player.room_id == room.id).all()
    return room, players


def update_player_role(
    db: Session,
    code: str,
    player_id: int,
    role: PlayerRole,
    ready: bool | None = None,
) -> tuple[Room, list[Player]]:
    """Update a player's role (artists or guessers)."""
    room = get_room_by_code(db, code)
    if not room:
        raise ValueError("Room not found")

    player = db.query(Player).filter(Player.id == player_id, Player.room_id == room.id).first()
    if not player:
        raise ValueError("Player not found")

    # Validation: Cannot switch teams while ready
    if player.ready and ready is not False:
        raise ValueError("Cannot switch teams while marked ready. Please unready first.")

    player.role = PlayerRole(normalize_role(role))
    if ready is not None:
        player.ready = ready

    db.commit()
    players = db.query(Player).filter(Player.room_id == room.id).all()
    return room, players

def update_player_ready(
    db: Session,
    code: str,
    player_id: int,
    ready: bool,
) -> tuple[Room, list[Player]]:
    """Toggle or set a player's ready state."""
    room = get_room_by_code(db, code)
    if not room:
        raise ValueError("Room not found")

    player = db.query(Player).filter(Player.id == player_id, Player.room_id == room.id).first()
    if not player:
        raise ValueError("Player not found")

    player.ready = ready
    db.commit()

    players = db.query(Player).filter(Player.room_id == room.id).all()
    return room, players

def leave_room(
    db: Session,
    code: str,
    player_id: int,
) -> tuple[Room | None, Player | None, list[Player]]:
    """Remove a player from a room, transferring host or deleting room if empty."""
    room = get_room_by_code(db, code)
    if not room:
        return None, None, []

    player = (
        db.query(Player)
        .filter(Player.id == player_id, Player.room_id == room.id)
        .first()
    )
    if not player:
        return room, None, db.query(Player).filter(Player.room_id == room.id).all()

    was_host = player.is_host

    db.delete(player)
    db.flush()

    remaining_players = (
        db.query(Player)
        .filter(Player.room_id == room.id)
        .all()
    )

    if not remaining_players:
        db.delete(room)
        db.commit()
        return None, player, []

    if was_host:
        remaining_players[0].is_host = True
        db.flush()

    db.commit()
    db.refresh(room)
    return room, player, remaining_players


def get_room_by_code(db: Session, code: str) -> Room | None:
    """Find a room by code."""
    return db.query(Room).filter(Room.code == code.strip().upper()).first()


def get_room_with_players(
    db: Session, code: str
) -> tuple[Room, list[Player]] | None:
    """Find a room and all its players."""
    room = get_room_by_code(db, code)
    if not room:
        return None
    players = (
        db.query(Player)
        .filter(Player.room_id == room.id)
        .all()
    )
    return room, players