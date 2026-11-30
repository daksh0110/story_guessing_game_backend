from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
import app.schema.room as RoomSchema
from app.schema.player import (
    PlayerData,
    UpdatePlayerRoleRequest,
    UpdatePlayerReadyRequest,
)
from app.schema.response import ApiResponse
import app.service.room_service as room_service
from app.util.socketio import emit_to_room, enter_room_safe

router = APIRouter(
    prefix="/rooms",
    tags=["room"],
    responses={404: {"description": "Not found"}},
)


@router.post(
    "/create",
    response_model=ApiResponse[RoomSchema.RoomData],
    status_code=201,
)
async def create_room_endpoint(
    data: RoomSchema.CreateRoomRequest,
    db: Session = Depends(get_db),
):
    try:
        room, host, players = room_service.create_room(db, data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if data.socket_id:
        await enter_room_safe(data.socket_id, room.code)

    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]
    host_schema = room_service.build_player_data(host, room.configuration)

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Room created successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=RoomSchema.RoomConfiguration.model_validate(
                room.configuration
            ),
            players=player_schemas,
            current_player=host_schema,
        ),
    )


@router.post(
    "/join",
    response_model=ApiResponse[RoomSchema.RoomData],
    status_code=200,
)
async def join_room_endpoint(
    data: RoomSchema.JoinRoomRequest,
    db: Session = Depends(get_db),
):
    try:
        room, player, players = room_service.join_room(db, data)
    except ValueError as exc:
        status_code = 404 if "not found" in str(exc).lower() else 400
        raise HTTPException(status_code=status_code, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    player_schema = room_service.build_player_data(player, room.configuration)
    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]

    if data.socket_id:
        await enter_room_safe(data.socket_id, room.code)

    await emit_to_room(
        room.code,
        "room.player_joined",
        {
            "player": player_schema.model_dump(mode="json"),
            "players": [p.model_dump(mode="json") for p in player_schemas],
            "room_code": room.code,
        },
    )

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Joined room successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=RoomSchema.RoomConfiguration.model_validate(
                room.configuration
            ),
            players=player_schemas,
            current_player=player_schema,
        ),
    )


@router.get(
    "/{code}",
    response_model=ApiResponse[RoomSchema.RoomData],
)
def get_room_endpoint(
    code: str,
    db: Session = Depends(get_db),
):
    result = room_service.get_room_with_players(db, code)
    if not result:
        raise HTTPException(status_code=404, detail="Room not found")

    room, players = result
    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Room retrieved successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=RoomSchema.RoomConfiguration.model_validate(
                room.configuration
            ),
            players=player_schemas,
        ),
    )


@router.patch(
    "/{code}/settings",
    response_model=ApiResponse[RoomSchema.RoomData],
)
async def update_settings_endpoint(
    code: str,
    data: RoomSchema.UpdateSettingsRequest,
    db: Session = Depends(get_db),
):
    try:
        room, players = room_service.update_room_settings(db, code, data)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]
    room_config = RoomSchema.RoomConfiguration.model_validate(room.configuration)

    await emit_to_room(
        room.code,
        "room.settings_updated",
        {
            "room_code": room.code,
            "configuration": room_config.model_dump(mode="json"),
            "players": [p.model_dump(mode="json") for p in player_schemas],
        },
    )

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Room settings updated successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=room_config,
            players=player_schemas,
        ),
    )


@router.patch(
    "/{code}/players/{player_id}/role",
    response_model=ApiResponse[RoomSchema.RoomData],
)
async def update_player_role_endpoint(
    code: str,
    player_id: int,
    data: UpdatePlayerRoleRequest,
    db: Session = Depends(get_db),
):
    try:
        room, players = room_service.update_player_role(
            db, code, player_id, data.role, data.ready
        )
    except ValueError as exc:
        err_msg = str(exc)
        status_code = 404 if "not found" in err_msg.lower() else 400
        raise HTTPException(status_code=status_code, detail=err_msg)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]
    updated_player = next((p for p in player_schemas if p.id == player_id), None)

    await emit_to_room(
        room.code,
        "room.player_updated",
        {
            "player": updated_player.model_dump(mode="json") if updated_player else None,
            "players": [p.model_dump(mode="json") for p in player_schemas],
            "room_code": room.code,
        },
    )

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Player role updated successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=RoomSchema.RoomConfiguration.model_validate(
                room.configuration
            ),
            players=player_schemas,
            current_player=updated_player,
        ),
    )


@router.patch(
    "/{code}/players/{player_id}/ready",
    response_model=ApiResponse[RoomSchema.RoomData],
)
async def update_player_ready_endpoint(
    code: str,
    player_id: int,
    data: UpdatePlayerReadyRequest,
    db: Session = Depends(get_db),
):
    try:
        room, players = room_service.update_player_ready(
            db, code, player_id, data.ready
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    player_schemas = [
        room_service.build_player_data(p, room.configuration) for p in players
    ]
    updated_player = next((p for p in player_schemas if p.id == player_id), None)

    await emit_to_room(
        room.code,
        "room.player_updated",
        {
            "player": updated_player.model_dump(mode="json") if updated_player else None,
            "players": [p.model_dump(mode="json") for p in player_schemas],
            "room_code": room.code,
        },
    )

    return ApiResponse[RoomSchema.RoomData](
        success=True,
        message="Player ready state updated successfully",
        data=RoomSchema.RoomData(
            id=room.id,
            code=room.code,
            configuration=RoomSchema.RoomConfiguration.model_validate(
                room.configuration
            ),
            players=player_schemas,
            current_player=updated_player,
        ),
    )


@router.post(
    "/{code}/leave",
    response_model=ApiResponse[dict],
)
async def leave_room_endpoint(
    code: str,
    data: RoomSchema.LeaveRoomRequest,
    db: Session = Depends(get_db),
):
    try:
        room, player, remaining = room_service.leave_room(
            db, code, data.player_id
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if player:
        if player.sid:
            try:
                from app.util.socketio import sio
                await sio.leave_room(player.sid, code.upper())
            except Exception:
                pass

        remaining_schemas = []
        if room:
            remaining_schemas = [
                room_service.build_player_data(p, room.configuration).model_dump(mode="json")
                for p in remaining
            ]

        await emit_to_room(
            code,
            "room.player_left",
            {
                "player_id": player.id,
                "name": player.name,
                "room_code": code.upper(),
                "players": remaining_schemas,
            },
        )

    return ApiResponse[dict](
        success=True,
        message="Left room successfully",
        data={"left": True},
    )