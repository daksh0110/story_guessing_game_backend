from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.model.player import Player
from app.model.room import Room

from app.schema.player import PlayerDetailsBySID


def create_player(db: Session, player: Player) -> Player:
    """Create and return a player."""
    try:
        db.add(player)
        db.commit()
        db.refresh(player)
        return player
    except Exception:
        db.rollback()
        raise


def get_player_by_id(db: Session, player_id: int) -> Player | None:
    """Find a player by their ID."""
    return db.query(Player).filter(Player.id == player_id).first()


def get_players_by_room(db: Session, room_id: int) -> list[Player]:
    """Retrieve all players in a room."""
    return db.query(Player).filter(Player.room_id == room_id).all()


def clear_sid_from_other_players(
    db: Session,
    socket_id: str | None,
    keep_player_id: int | None = None,
) -> None:
    """Detach a socket ID from any previous player rows before binding it."""
    if not socket_id:
        return
    query = db.query(Player).filter(Player.sid == socket_id)
    if keep_player_id is not None:
        query = query.filter(Player.id != keep_player_id)
    query.update({Player.sid: None}, synchronize_session=False)


def update_player_socket(
    db: Session,
    player_id: int,
    socket_id: str,
) -> Player | None:
    """Associate a session socket ID with an existing player and mark connected."""
    player = get_player_by_id(db, player_id)
    if not player:
        return None

    try:
        clear_sid_from_other_players(db, socket_id, keep_player_id=player.id)
        player.sid = socket_id
        player.connected = True
        player.disconnected_at = None
        db.commit()
        db.refresh(player)
        return player
    except Exception:
        db.rollback()
        raise


def disconnect_player_by_sid(
    db: Session,
    socket_id: str,
) -> Player | None:
    """Mark a player disconnected by socket ID."""
    player = db.query(Player).filter(Player.sid == socket_id).first()
    if not player:
        return None

    try:
        player.connected = False
        player.disconnected_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(player)
        return player
    except Exception:
        db.rollback()
        raise


def get_player_by_sid(
    db: Session,
    socket_id: str,
) -> PlayerDetailsBySID | None:
    """get player by socket id"""
    player = (
        db.query(Player)
        .filter(Player.sid == socket_id)
        .order_by(Player.id.desc())
        .first()
    )
    if not player:
        return None
    room = db.query(Room).filter(Room.id == player.room_id).first()
    if not room:
        return None
    return PlayerDetailsBySID(
        room_id=room.id,
        room_code=room.code,
        connected=player.connected,
        is_host=player.is_host,
        name=player.name,
        ready=player.ready,
        role=player.role,
        player_id=player.id,
    )
