from app.service.player_service import (
    clear_sid_from_other_players,
    get_player_by_id,
    get_player_by_sid,
)
from app.util.async_tasks import run_delay_timer
import asyncio
from app.schema.response import ApiResponse
from app.schema.room import (
    BroadCastMessage,
    ChatScope,
    StartGameData,
    StartGameResponseData,
)
import logging
from datetime import datetime, timezone
import socketio
from app.db.database import SessionLocal, settings
from app.model.player import Player, PlayerRole
from app.model.room import Room, RoomStatus
from pydantic import ValidationError
from app.schema.response import ok, fail
import app.service.room_service as RoomService

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=[
        origin.strip()
        for origin in settings.socketio_cors_origins.split(",")
        if origin.strip()
    ],
)

room_timers: dict[str, asyncio.Task] = {}


async def enter_room_safe(sid: str, room_code: str):
    """Safely add a socket connection to a room channel."""
    if not sid or not room_code:
        return
    try:
        await sio.enter_room(sid, room_code.upper())
        logger.info("Socket %s entered room %s", sid, room_code)
    except Exception as exc:
        logger.warning("Could not add socket %s to room %s: %s", sid, room_code, exc)


async def emit_to_room(room_code: str, event: str, data: dict):
    """Emit an event to all clients in a room."""
    try:
        await sio.emit(event, data, room=room_code.upper())
        logger.info("Emitted %s to room %s", event, room_code)
    except Exception as exc:
        logger.warning("Failed emitting %s to room %s: %s", event, room_code, exc)


@sio.on
async def connect(sid, environ, auth):
    auth_keys = list(auth.keys()) if isinstance(auth, dict) else []
    logger.info("Client connected: sid=%s, auth_keys=%s", sid, auth_keys)


@sio.on
async def disconnect(sid, reason):
    logger.info("Client disconnected: sid=%s, reason=%s", sid, reason)
    try:
        with SessionLocal() as db:
            player = db.query(Player).filter(Player.sid == sid).first()
            if player:
                player.connected = False
                player.disconnected_at = datetime.now(timezone.utc)
                room = db.query(Room).filter(Room.id == player.room_id).first()
                db.commit()
                if room:
                    await emit_to_room(
                        room.code,
                        "room.player_left",
                        {
                            "player_id": player.id,
                            "name": player.name,
                            "room_code": room.code,
                        },
                    )
    except Exception as exc:
        logger.error("Error during disconnect cleanup: %s", exc, exc_info=True)


@sio.on("client.ping")
async def handle_ping(sid, data):
    logger.info("Ping received: sid=%s, data=%s", sid, data)
    return {
        "event": "server.pong",
        "server_time": datetime.now(timezone.utc).isoformat(),
    }


@sio.on("room.join")
async def handle_room_join(sid, data):
    """Socket event for joining a room channel and linking session socket ID."""
    logger.info("room.join received from sid=%s with data=%s", sid, data)
    if not isinstance(data, dict):
        return {"success": False, "message": "Invalid payload"}

    room_code = data.get("code") or data.get("room_code")
    player_id = data.get("player_id")

    if not room_code:
        return {"success": False, "message": "Room code is required"}

    room_code = str(room_code).strip().upper()
    await enter_room_safe(sid, room_code)

    updated_player = None
    if player_id:
        try:
            with SessionLocal() as db:
                player = db.query(Player).filter(Player.id == player_id).first()
                if player:
                    clear_sid_from_other_players(db, sid, keep_player_id=player.id)
                    player.sid = sid
                    player.connected = True
                    player.disconnected_at = None
                    db.commit()
                    db.refresh(player)
                    updated_player = {
                        "id": player.id,
                        "name": player.name,
                        "room_id": player.room_id,
                        "is_host": player.is_host,
                        "connected": player.connected,
                        "sid": player.sid,
                    }
        except Exception as exc:
            logger.error(
                "Failed to associate player_id %s with sid %s: %s", player_id, sid, exc
            )

    return {
        "success": True,
        "sid": sid,
        "room_code": room_code,
        "player": updated_player,
    }


@sio.on("player.associate")
async def handle_player_associate(sid, data):
    """Associate a player record with this socket ID."""
    if not isinstance(data, dict) or not data.get("player_id"):
        return {"success": False, "message": "player_id is required"}

    player_id = data["player_id"]
    try:
        with SessionLocal() as db:
            player = db.query(Player).filter(Player.id == player_id).first()
            if not player:
                return {"success": False, "message": "Player not found"}

            clear_sid_from_other_players(db, sid, keep_player_id=player.id)
            player.sid = sid
            player.connected = True
            player.disconnected_at = None
            db.commit()

            room = db.query(Room).filter(Room.id == player.room_id).first()
            if room:
                await enter_room_safe(sid, room.code)

            return {
                "success": True,
                "player_id": player.id,
                "sid": sid,
                "room_code": room.code if room else None,
            }
    except Exception as exc:
        logger.error("Failed to associate socket in player.associate: %s", exc)
        return {"success": False, "message": str(exc)}


@sio.on("room.set_role")
async def handle_set_role(sid, data):
    """Update a player's role (artists / guessers) and broadcast to the room."""
    logger.info("room.set_role received from sid=%s with data=%s", sid, data)
    if not isinstance(data, dict):
        return {"success": False, "message": "Invalid payload"}

    room_code = data.get("code") or data.get("room_code")
    player_id = data.get("player_id")
    role = data.get("role")
    ready = data.get("ready")

    if not room_code or not player_id or not role:
        return {"success": False, "message": "code, player_id, and role are required"}

    room_code = str(room_code).strip().upper()
    await enter_room_safe(sid, room_code)

    from app.service.room_service import update_player_role, build_player_data

    try:
        with SessionLocal() as db:
            room, players = update_player_role(
                db, room_code, int(player_id), str(role), ready
            )
            player_schemas = [
                build_player_data(p, room.configuration).model_dump(mode="json")
                for p in players
            ]
            updated_player = next(
                (p for p in player_schemas if p["id"] == int(player_id)), None
            )

            await emit_to_room(
                room.code,
                "room.player_updated",
                {
                    "player": updated_player,
                    "players": player_schemas,
                    "room_code": room.code,
                },
            )
            return {"success": True, "players": player_schemas}
    except Exception as exc:
        logger.error("Failed to update player role: %s", exc)
        return {"success": False, "message": str(exc)}


@sio.on("room.set_ready")
async def handle_set_ready(sid, data):
    """Update a player's ready state and broadcast to the room."""
    logger.info("room.set_ready received from sid=%s with data=%s", sid, data)
    if not isinstance(data, dict):
        return {"success": False, "message": "Invalid payload"}

    room_code = data.get("code") or data.get("room_code")
    player_id = data.get("player_id")
    ready = data.get("ready")

    if not room_code or not player_id or ready is None:
        return {"success": False, "message": "code, player_id, and ready are required"}

    room_code = str(room_code).strip().upper()
    await enter_room_safe(sid, room_code)

    from app.service.room_service import update_player_ready, build_player_data

    try:
        with SessionLocal() as db:
            room, players = update_player_ready(
                db, room_code, int(player_id), bool(ready)
            )
            player_schemas = [
                build_player_data(p, room.configuration).model_dump(mode="json")
                for p in players
            ]
            updated_player = next(
                (p for p in player_schemas if p["id"] == int(player_id)), None
            )

            await emit_to_room(
                room.code,
                "room.player_updated",
                {
                    "player": updated_player,
                    "players": player_schemas,
                    "room_code": room.code,
                },
            )
            return {"success": True, "players": player_schemas}
    except Exception as exc:
        logger.error("Failed to update player ready state: %s", exc)
        return {"success": False, "message": str(exc)}


@sio.on("room.update_settings")
async def handle_update_settings(sid, data):
    from app.schema.room import UpdateSettingsRequest, RoomConfiguration

    """Host updates room settings (category, difficulty, max_players) and broadcast."""
    logger.info("room.update_settings received from sid=%s with data=%s", sid, data)
    try:
        request = UpdateSettingsRequest.model_validate(data)
    except ValidationError as e:
        logger.warning(
            "Validation failed on room.update_settings from sid=%s: %s", sid, e.errors()
        )
        return fail("Update Settings Validation error", e.errors())

    room_code = request.code
    if room_code is None:
        return fail("Room Code cannot be null")

    await enter_room_safe(sid, room_code)

    from app.service.room_service import update_room_settings, build_player_data
    from app.service.player_service import get_player_by_sid

    try:

        with SessionLocal() as db:
            player_details = get_player_by_sid(db, sid)
            if not player_details or player_details.room_code != room_code:
                return fail("Player not found in this room")
            if not player_details.is_host:
                return fail("Only the host can change room settings")
            if player_details.ready:
                return fail("Cannot change settings while marked ready. Unready first.")
            room, players = update_room_settings(db, room_code, request)
            player_schemas = [
                build_player_data(p, room.configuration).model_dump(mode="json")
                for p in players
            ]
            room_config = RoomConfiguration.model_validate(room.configuration)

            await emit_to_room(
                room.code,
                "room.settings_updated",
                {
                    "room_code": room.code,
                    "configuration": room_config.model_dump(mode="json"),
                    "players": player_schemas,
                },
            )
            return ok(
                "Settings updated successfully", room_config.model_dump(mode="json")
            )
    except Exception as exc:
        logger.error("Failed to update room settings: %s", exc)
        return fail(str(exc))


@sio.on("room.sync")
async def handle_room_sync(sid, data):
    """Full room sync requested by a client."""
    logger.info("room.sync received from sid=%s with data=%s", sid, data)
    if not isinstance(data, dict):
        return {"success": False, "message": "Invalid payload"}

    room_code = data.get("code") or data.get("room_code")
    player_id = data.get("player_id")

    if not room_code:
        return {"success": False, "message": "Room code is required"}

    from app.service.room_service import get_room_with_players, build_player_data
    from app.schema.room import RoomConfiguration

    room_code = str(room_code).strip().upper()
    await enter_room_safe(sid, room_code)

    try:
        with SessionLocal() as db:
            result = get_room_with_players(db, room_code)
            if not result:
                return {"success": False, "message": "Room not found"}

            room, players = result
            if player_id:
                player = db.query(Player).filter(Player.id == player_id).first()
                if player:
                    clear_sid_from_other_players(db, sid, keep_player_id=player.id)
                    player.sid = sid
                    player.connected = True
                    player.disconnected_at = None
                    db.commit()

            player_schemas = [
                build_player_data(p, room.configuration).model_dump(mode="json")
                for p in players
            ]
            room_config = RoomConfiguration.model_validate(room.configuration)

            sync_payload = {
                "id": room.id,
                "code": room.code,
                "configuration": room_config.model_dump(mode="json"),
                "players": player_schemas,
            }

            await sio.emit("room.synced", sync_payload, to=sid)
            return {"success": True, "data": sync_payload}
    except Exception as exc:
        logger.error("Failed to sync room: %s", exc)
        return {"success": False, "message": str(exc)}


@sio.on("room.leave")
async def handle_room_leave(sid, data):
    """Socket event for leaving a room channel."""
    logger.info("room.leave received from sid=%s with data=%s", sid, data)
    if not isinstance(data, dict):
        return {"success": False, "message": "Invalid payload"}

    room_code = data.get("code") or data.get("room_code")
    player_id = data.get("player_id")

    if not room_code:
        return {"success": False, "message": "Room code is required"}

    room_code = str(room_code).strip().upper()
    try:
        await sio.leave_room(sid, room_code)
    except Exception as exc:
        logger.warning(
            "Could not remove socket %s from room %s: %s", sid, room_code, exc
        )

    if player_id:
        from app.service.room_service import leave_room, build_player_data

        try:
            with SessionLocal() as db:
                room, player, remaining = leave_room(db, room_code, int(player_id))
                if not room:
                    old_task = room_timers.pop(room_code, None)
                    if old_task and not old_task.done():
                        old_task.cancel()
                if player:
                    remaining_schemas = []
                    if room:
                        remaining_schemas = [
                            build_player_data(p, room.configuration).model_dump(
                                mode="json"
                            )
                            for p in remaining
                        ]

                    await emit_to_room(
                        room_code,
                        "room.player_left",
                        {
                            "player_id": player.id,
                            "name": player.name,
                            "room_code": room_code,
                            "players": remaining_schemas,
                        },
                    )
        except Exception as exc:
            logger.error(
                "Failed to process leave_room for player %s: %s", player_id, exc
            )

    return {"success": True, "room_code": room_code}


@sio.on("room.start_game")
async def handle_start_game(sid, data):
    logger.info("room.start_game received from sid=%s with data=%s", sid, data)
    from app.schema.room import startGame

    try:
        request = startGame.model_validate(data)
    except ValidationError as e:
        logger.warning(
            "Validation failed on room.start_game from sid=%s: %s", sid, e.errors()
        )
        return fail("Start game validation error", e.errors())

    room_code = request.code
    if room_code is None:
        return fail("Room Code is required")

    await enter_room_safe(sid, room_code)

    try:
        with SessionLocal() as db:
            response: ApiResponse[StartGameResponseData] = RoomService.start_game(
                db, sid, room_code
            )
            if not response.get("success"):
                return response
            data = response.get("data") or {}
            game_data = data.get("game") or {}
            round_players = data.get("round_players") or []
            logger.error(f"response error: {response}")
            await emit_to_room(room_code, "room.game_started", game_data)

            sid_by_player_id = {
                p["id"]: p.get("sid") for p in game_data.get("players_data", [])
            }
            for rp in round_players:
                player_sid = sid_by_player_id.get(rp.get("player_id"))
                if not player_sid:
                    continue

                if rp.get("role") == PlayerRole.ARTISTS.value and rp.get("prompt"):
                    await sio.emit(
                        "player.scene_card",
                        {"role": PlayerRole.ARTISTS.value, "prompt": rp["prompt"]},
                        to=player_sid,
                    )
                else:
                    await sio.emit(
                        "player.scene_card",
                        {"role": PlayerRole.GUESSERS.value, "prompt": None},
                        to=player_sid,
                    )

            delay_sec = max(
                0,
                (
                    datetime.fromisoformat(str(game_data["round_time"]))
                    - datetime.now(timezone.utc)
                ).total_seconds(),
            )
            schedule_planning_timer(room_code, delay_sec)
            return ok(
                message=response.get("message", "Game started successfully"),
                data=game_data,
            )
    except Exception as exc:
        logger.error("Failed to start game: %s", exc)
        return fail(str(exc))


@sio.on("drawing.event")
async def handle_drawing_event(sid, data):
    """Relay live drawing events to other players in the room without DB writes."""
    if not isinstance(data, dict):
        return

    room_code = data.get("roomCode") or data.get("room_code")
    if not room_code:
        return

    normalized_code = str(room_code).strip().upper()
    await enter_room_safe(sid, normalized_code)
    await sio.emit(
        "drawing.event",
        data,
        room=normalized_code,
        skip_sid=sid,
    )


def schedule_guessing_timer(room_code: str, duration_sec: float):
    old_task = room_timers.pop(room_code, None)
    if old_task:
        old_task.cancel()

    async def on_guessing_ended():
        from app.model.game_round import GameRound, RoundStatus
        from app.model.round_player import RoundPlayer

        with SessionLocal() as db:
            pending_rows = (
                db.query(Player.sid)
                .join(RoundPlayer, RoundPlayer.player_id == Player.id)
                .join(GameRound, GameRound.id == RoundPlayer.round_id)
                .join(Room, Room.id == GameRound.room_id)
                .filter(
                    Room.code == room_code,
                    GameRound.status == RoundStatus.GUESSING,
                    RoundPlayer.role == PlayerRole.GUESSERS,
                    RoundPlayer.guess.is_(None),
                )
                .all()
            )
            pending_sids = [row[0] for row in pending_rows if row[0]]

        if pending_sids:
            for player_sid in pending_sids:
                await sio.emit(
                    "round.request_final_guess",
                    {"room_code": room_code},
                    to=player_sid,
                )
            await asyncio.sleep(1.5)

        with SessionLocal() as db:
            from app.service.game_round_service import move_round_to_gallery

            reveal_payload = move_round_to_gallery(db, room_code)
        if reveal_payload:
            await emit_to_room(room_code, "room.round_finished", reveal_payload)

    room_timers[room_code] = asyncio.create_task(
        run_delay_timer(duration_sec, on_guessing_ended)
    )


def schedule_planning_timer(room_code: str, duration_sec: float):
    old_task = room_timers.pop(room_code, None)
    if old_task:
        old_task.cancel()

    async def on_planning_ended():
        with SessionLocal() as db:
            from app.service.game_round_service import move_round_to_drawing

            draw_ends_at = move_round_to_drawing(db, room_code)
        if draw_ends_at:
            await emit_to_room(
                room_code,
                "room.phase_changed",
                {
                    "room_code": room_code,
                    "status": RoomStatus.DRAWING.value,
                    "round_ends_at": draw_ends_at.isoformat(),
                },
            )
            delay_sec = max(
                0,
                (draw_ends_at - datetime.now(timezone.utc)).total_seconds(),
            )
            schedule_drawing_timer(room_code, delay_sec)

    room_timers[room_code] = asyncio.create_task(
        run_delay_timer(duration_sec, on_planning_ended)
    )


def schedule_drawing_timer(room_code: str, duration_sec: float):
    old_task = room_timers.pop(room_code, None)
    if old_task:
        old_task.cancel()

    async def on_drawing_ended():
        with SessionLocal() as db:
            from app.service.game_round_service import move_round_to_guessing

            guess_ends_at = move_round_to_guessing(db, room_code)
        if guess_ends_at:
            await emit_to_room(
                room_code,
                "room.phase_changed",
                {
                    "room_code": room_code,
                    "status": RoomStatus.GUESSING.value,
                    "round_ends_at": guess_ends_at.isoformat(),
                },
            )
            from app.util.game_settings import GAME_GUESSING_TIME

            schedule_guessing_timer(room_code, GAME_GUESSING_TIME / 1000)

    room_timers[room_code] = asyncio.create_task(
        run_delay_timer(duration_sec, on_drawing_ended)
    )


@sio.on("drawing.final")
async def drawing_submission(sid, data):
    from app.service.round_player_service import submit_drawing

    try:
        with SessionLocal() as db:
            await submit_drawing(db, sid, data)
        return ok("Final drawing saved")
    except ValidationError as e:
        logger.warning(
            "Validation failed on drawing.final from sid=%s: %s", sid, e.errors()
        )
        return fail("Invalid drawing data", e.errors())
    except Exception as exc:
        logger.error("Failed to save final drawing for sid=%s: %s", sid, exc)
        return fail(str(exc))


@sio.on("room.chat_message")
async def broadcast_chat_message(sid, data):
    from app.service.player_service import get_player_by_sid

    try:
        request = BroadCastMessage.model_validate(data)
        text = request.text.strip()
        if not request.code or not text:
            return fail("Room code and message text are required")

        with SessionLocal() as db:
            player = get_player_by_sid(db, sid)
            if not player or player.room_code != request.code:
                raise ValueError("Only a player in this room can send messages")

            room = db.query(Room).filter(Room.id == player.room_id).first()
            is_active_round = bool(
                room
                and room.status
                in (RoomStatus.PLANNING, RoomStatus.DRAWING, RoomStatus.GUESSING)
            )
            is_team_scoped = is_active_round and request.scope == ChatScope.TEAM
            teammate_sids: list[str] = []
            if is_team_scoped:
                teammates = (
                    db.query(Player.sid)
                    .filter(
                        Player.room_id == player.room_id,
                        Player.role == player.role,
                    )
                    .all()
                )
                teammate_sids = [row[0] for row in teammates if row[0]]

        await enter_room_safe(sid, request.code)
        payload = {
            "id": request.id,
            "player_id": player.player_id,
            "name": player.name,
            "text": text[:300],
            "scope": ChatScope.TEAM.value if is_team_scoped else ChatScope.ROOM.value,
            "sent_at": int(datetime.now(timezone.utc).timestamp() * 1000),
        }

        if is_team_scoped:
            for target_sid in teammate_sids:
                await sio.emit("room.chat_message", payload, to=target_sid)
        else:
            await emit_to_room(request.code, "room.chat_message", payload)

        return ok("Message sent")
    except ValidationError as e:
        logger.warning(
            "Validation failed on room.chat_message from sid=%s: %s", sid, e.errors()
        )
        return fail("Invalid chat message", e.errors())
    except Exception as exc:
        logger.error("Failed to broadcast chat message for sid=%s: %s", sid, exc)
        return fail(str(exc))


@sio.on("round.propose_guess")
async def handle_propose_guess(sid, data):
    """Save a Guesser's proposed final guess and broadcast updated guesses."""
    from app.service.round_player_service import propose_guess

    try:
        with SessionLocal() as db:
            room_code, guesses, all_submitted = propose_guess(db, sid, data)

        await emit_to_room(
            room_code,
            "round.guesses_updated",
            {"room_code": room_code, "guesses": guesses},
        )

        if all_submitted:
            old_task = room_timers.pop(room_code, None)
            if old_task and not old_task.done():
                old_task.cancel()

            with SessionLocal() as db:
                from app.service.game_round_service import move_round_to_gallery

                reveal_payload = move_round_to_gallery(db, room_code)
            if reveal_payload:
                await emit_to_room(room_code, "room.round_finished", reveal_payload)

        return ok("Final guess submitted", {"guesses": guesses})
    except ValidationError as e:
        logger.warning(
            "Validation failed on round.propose_guess from sid=%s: %s",
            sid,
            e.errors(),
        )
        return fail("Invalid guess payload", e.errors())
    except Exception as exc:
        logger.error("Failed to submit guess for sid=%s: %s", sid, exc)
        return fail(str(exc))
