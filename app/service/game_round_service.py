from app.service.round_player_service import switch_round_players, create_round_player
from datetime import datetime, timezone
from app.util.game_settings import GAME_TIME_MS, get_game_time
from app.util.stories import pick_story_for_round
from app.model.player import Player, PlayerRole
from app.schema.room import RoomConfiguration
from app.schema.response import fail
from app.model.room import Room
from app.schema.round_player import CreateRoundPlayer
from sqlalchemy import func
from app.model.game_round import GameRound, RoundStatus
from app.schema.game_round import CreateGameRound
from sqlalchemy.orm import Session


def fetch_current_round(db: Session, round_id: int):
    existing_round = db.query(GameRound).filter(GameRound.id == round_id).first()
    if existing_round is None:
        raise ValueError("Round does not exist")

    return existing_round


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
        status=RoundStatus.DRAWING,
        sentence=request.sentence,
        round_ends_at=request.round_ends_at,
    )

    db.add(game_round_document)
    db.flush()
    db.refresh(game_round_document)

    return game_round_document


def start_round(db: Session, round_details: CreateGameRound):
    try:
        room = db.query(Room).filter(Room.id == round_details.room_id).first()

        if room is None:
            raise ValueError("Room does not exist")
        room_config = RoomConfiguration.model_validate(room.configuration)
        room_category = room_config.category
        players = db.query(Player).filter(Player.room_id == round_details.room_id).all()
        drawers = [p for p in players if p.role == PlayerRole.ARTISTS]
        sentence, prompts = pick_story_for_round(
            category=room_category, num_artists=len(drawers)
        )
        round_ends_at = datetime.now(timezone.utc) + get_game_time(
            difficulty=room_config.difficulty
        )
        round_details.sentence = sentence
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

        sentence, prompts = pick_story_for_round(
            category=room_category,
            num_artists=len(drawers_details),
        )
        game_round.sentence = sentence
        for drawer, drawer_prompt in zip(drawers_details, prompts):
            drawer.prompt = drawer_prompt
                    
                
        created_players = []
        for p in player_details:
            created_players.append(create_round_player(db, p))

        db.commit()
        db.refresh(game_round)
        return game_round, created_players
    except Exception:
        db.rollback()
        raise
