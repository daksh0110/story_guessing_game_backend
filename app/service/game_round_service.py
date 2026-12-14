from app.model.round_player import RoundPlayer
from datetime import datetime, timezone, timedelta
from app.util.game_settings import GAME_GUESSING_TIME, GAME_PLANNING_TIME, get_game_time
from app.util.stories import pick_story_for_round
from app.model.player import Player, PlayerRole
from app.schema.room import RoomConfiguration
from app.schema.response import fail
from app.model.room import Room, RoomStatus
from app.schema.round_player import CreateRoundPlayer
from sqlalchemy import func
from app.model.game_round import GameRound, RoundStatus
from app.schema.game_round import CreateGameRound
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified


def fetch_current_round(db: Session, round_id: int):
    existing_round = db.query(GameRound).filter(GameRound.id == round_id).first()
    if existing_round is None:
        raise ValueError("Round does not exist")

    return existing_round


def fetch_last_round_from_room_id(db: Session, room_id: int) -> GameRound | None:
    last_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == room_id)
        .order_by(GameRound.round_number.desc())
        .first()
    )

    if last_round is None:
        raise ValueError("No rounds exist for this room")

    return last_round


def create_game_round(db: Session, data: CreateGameRound):

    request: CreateGameRound = CreateGameRound.model_validate(data)

    max_round = (
        db.query(func.max(GameRound.round_number))
        .filter(GameRound.room_id == request.room_id)
        .scalar()
    )

    round_no = (max_round or 0) + 1

    game_round_document = GameRound(
        room_id=request.room_id,
        round_number=round_no,
        status=RoundStatus.PLANNING,
        sentence=request.sentence,
        round_ends_at=request.round_ends_at,
    )

    db.add(game_round_document)
    db.flush()
    db.refresh(game_round_document)

    return game_round_document


def start_round(db: Session, round_details: CreateGameRound):
    from app.service.round_player_service import (
        switch_round_players,
        create_round_player,
    )

    try:
        room = db.query(Room).filter(Room.id == round_details.room_id).first()

        if room is None:
            raise ValueError("Room does not exist")
        room_config = RoomConfiguration.model_validate(room.configuration)
        room_category = room_config.category
        round_ends_at = datetime.now(timezone.utc) + timedelta(
            milliseconds=GAME_PLANNING_TIME
        )
        round_details.sentence = ""
        round_details.round_ends_at = round_ends_at
        game_round = create_game_round(db=db, data=round_details)

        if game_round is None:
            raise ValueError("failed to create game round")

        # create round_players
        previous_round = (
            db.query(GameRound)
            .filter(
                GameRound.room_id == room.id,
                GameRound.round_number == game_round.round_number - 1,
            )
            .first()
        )

        player_details = switch_round_players(
            db,
            round_id=game_round.id,
            room_id=room.id,
            previous_round_id=previous_round.id if previous_round else None,
        )
        drawers_details = [p for p in player_details if p.role == PlayerRole.ARTISTS]
        used_sentences = {
            row[0]
            for row in (
                db.query(GameRound.sentence)
                .filter(
                    GameRound.room_id == room.id,
                    GameRound.id != game_round.id,
                    GameRound.sentence.isnot(None),
                )
                .all()
            )
            if row[0]
        }

        sentence = pick_story_for_round(
            category=room_category,
            artist_count=len(drawers_details),
            used_sentences=used_sentences,
        )
        game_round.sentence = sentence
        for drawer in drawers_details:
            drawer.prompt = sentence

        created_players = []
        for p in player_details:
            created_players.append(create_round_player(db, p))

        db.commit()
        db.refresh(game_round)
        return game_round, created_players
    except Exception:
        db.rollback()
        raise


def move_round_to_drawing(db: Session, room_code: str) -> datetime | None:
    """Move active PLANNING round to DRAWING and return draw_ends_at."""
    room = db.query(Room).filter(Room.code == room_code.strip().upper()).first()
    if not room or room.status != RoomStatus.PLANNING:
        return None

    latest_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == room.id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not latest_round or latest_round.status != RoundStatus.PLANNING:
        return None

    room_config = RoomConfiguration.model_validate(room.configuration)
    draw_ends_at = datetime.now(timezone.utc) + get_game_time(
        difficulty=room_config.difficulty
    )
    latest_round.status = RoundStatus.DRAWING
    latest_round.round_ends_at = draw_ends_at
    room.status = RoomStatus.DRAWING
    db.commit()

    return draw_ends_at


def move_round_to_guessing(db: Session, room_code: str) -> datetime | None:
    """Move active DRAWING round to GUESSING and return guess_ends_at."""
    room = db.query(Room).filter(Room.code == room_code.strip().upper()).first()
    if not room or room.status != RoomStatus.DRAWING:
        return None

    latest_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == room.id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not latest_round or latest_round.status != RoundStatus.DRAWING:
        return None

    guess_ends_at = datetime.now(timezone.utc) + timedelta(
        milliseconds=GAME_GUESSING_TIME
    )
    latest_round.status = RoundStatus.GUESSING
    latest_round.round_ends_at = guess_ends_at
    room.status = RoomStatus.GUESSING
    db.commit()

    return guess_ends_at


def move_round_to_gallery(db: Session, room_code: str) -> dict | None:
    """Move active GUESSING round to GALLERY and return reveal payload."""
    room = db.query(Room).filter(Room.code == room_code.strip().upper()).first()
    if not room or room.status != RoomStatus.GUESSING:
        return None

    latest_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == room.id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not latest_round or latest_round.status != RoundStatus.GUESSING:
        return None

    latest_round.status = RoundStatus.GALLERY
    room.status = RoomStatus.GALLERY
    db.commit()

    round_players = (
        db.query(RoundPlayer, Player.name)
        .join(Player, Player.id == RoundPlayer.player_id)
        .filter(RoundPlayer.round_id == latest_round.id)
        .all()
    )

    scenes: dict[str, str] = {}
    drawings: dict[str, list] = {}
    guesses: list[dict] = []

    for rp, player_name in round_players:
        if rp.role == PlayerRole.ARTISTS:
            if rp.prompt:
                scenes[str(rp.player_id)] = rp.prompt
            if rp.drawing_data is not None:
                drawings[str(rp.player_id)] = rp.drawing_data
        elif rp.role == PlayerRole.GUESSERS:
            guesses.append(
                {
                    "player_id": rp.player_id,
                    "name": player_name,
                    "guess": rp.guess or "",
                    "score": 0,
                }
            )

    submitted_guesses = [g for g in guesses if g["guess"].strip()]
    if submitted_guesses:
        from app.schema.sentence import EmbedData, GuessData
        from app.service.sentence_transformer_service import generate_guessing_score

        scored_items = generate_guessing_score(
            EmbedData(
                sentence=latest_round.sentence,
                guess_data=[
                    GuessData(player_id=g["player_id"], guess=g["guess"])
                    for g in submitted_guesses
                ],
            )
        )
        score_by_id = {
            item.player_id: int(round(item.guess_score or 0))
            for item in scored_items
        }
        for g in guesses:
            g["score"] = score_by_id.get(g["player_id"], 0)

    team_score = (
        int(round(sum(g["score"] for g in guesses) / len(guesses)))
        if guesses
        else 0
    )

    # Persist cumulative player scores (awarded to Guessers) & round history in room.configuration
    config = dict(room.configuration or {})
    player_scores: dict[str, int] = dict(config.get("player_scores", {}))
    for g in guesses:
        pid_key = str(g["player_id"])
        player_scores[pid_key] = int(player_scores.get(pid_key, 0)) + team_score

    round_history: list[dict] = list(config.get("round_history", []))
    if not any(r.get("round_number") == latest_round.round_number for r in round_history):
        round_history.append(
            {
                "round_number": latest_round.round_number,
                "sentence": latest_round.sentence,
                "team_score": team_score,
            }
        )

    config["player_scores"] = player_scores
    config["round_history"] = round_history
    room.configuration = config
    flag_modified(room, "configuration")
    db.commit()

    return {
        "room_code": room.code,
        "status": RoomStatus.GALLERY.value,
        "sentence": latest_round.sentence,
        "scenes": scenes,
        "drawings": drawings,
        "guesses": guesses,
        "team_score": team_score,
        "player_scores": player_scores,
        "round_history": round_history,
    }
