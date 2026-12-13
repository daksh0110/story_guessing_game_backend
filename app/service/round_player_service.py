from app.exception_handlers import logger
from app.service.player_service import get_player_by_sid
from app.model.game_round import GameRound, RoundStatus
from app.model.player import Player, PlayerRole
from app.model.round_player import RoundPlayer
from app.schema.round_player import (
    CreateRoundPlayer,
    FinalDrawingRequest,
    ProposeGuessRequest,
)
from sqlalchemy.orm import Session


def find_round_player_by_player_id_and_round_id(
    db: Session, player_id: int, round_id
) -> RoundPlayer | None:

    round_player_details = (
        db.query(RoundPlayer)
        .filter(RoundPlayer.player_id == player_id, RoundPlayer.round_id == round_id)
        .first()
    )

    if round_player_details is None:
        raise ValueError("Round Player is not found")

    return round_player_details


def create_round_player(db: Session, data: CreateRoundPlayer):

    request: CreateRoundPlayer = CreateRoundPlayer.model_validate(data)

    existing_round = (
        db.query(GameRound).filter(GameRound.id == request.round_id).first()
    )
    if existing_round is None:
        raise ValueError("Round does not exist")

    player_data = request.model_dump(exclude={"round_id", "sid"})
    new_player = RoundPlayer(round_id=existing_round.id, **player_data)

    db.add(new_player)
    db.flush()

    return new_player


def find_round_players(db: Session, round_id: int):

    round_players = db.query(RoundPlayer).filter(RoundPlayer.round_id == round_id).all()
    return round_players


def switch_round_players(
    db: Session, round_id: int, room_id: int, previous_round_id: int = None
):
    ROLE_SWITCH = {
        PlayerRole.ARTISTS: PlayerRole.GUESSERS,
        PlayerRole.GUESSERS: PlayerRole.ARTISTS,
    }
    player_details: list[CreateRoundPlayer] = []
    round_players = (
        find_round_players(db, previous_round_id)
        if previous_round_id is not None
        else []
    )
    if not round_players:
        players = db.query(Player).filter(Player.room_id == room_id).all()
        player_details = [
            CreateRoundPlayer(
                round_id=round_id,
                player_id=p.id,
                role=p.role,
            )
            for p in players
        ]
    else:

        player_details = [
            CreateRoundPlayer(
                round_id=round_id, player_id=p.player_id, role=ROLE_SWITCH[p.role]
            )
            for p in round_players
        ]

    return player_details


async def submit_drawing(db: Session, sid: str, data: FinalDrawingRequest):
    request = FinalDrawingRequest.model_validate(data)
    player_details = get_player_by_sid(db, sid)
    if not player_details:
        raise ValueError("Player not found for this socket")

    room_code = player_details.room_code
    last_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == player_details.room_id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not last_round:
        raise ValueError("No active round found")
    last_round_id: int = last_round.id

    round_player = find_round_player_by_player_id_and_round_id(
        db, player_details.player_id, last_round_id
    )

    role = round_player.role

    if role != PlayerRole.ARTISTS:
        logger.warning("Role is not matching for sid:%s", sid)
        raise ValueError("Only Artist can submit a drawing")

    if room_code is None:
        logger.warning("Room Code is missing for sid:%s", sid)
        raise ValueError("Room code is missing")

    round_player.drawing_data = [s.model_dump(mode="json") for s in request.strokes]
    db.commit()


def propose_guess(
    db: Session, sid: str, data: dict
) -> tuple[str, list[dict[str, int | str]], bool]:
    """Save a Guesser's proposed final guess for the active GUESSING round."""
    request = ProposeGuessRequest.model_validate(data)
    guess_text = request.guess.strip()
    if not guess_text:
        raise ValueError("Guess cannot be empty")

    player_details = get_player_by_sid(db, sid)
    if not player_details or not player_details.room_code:
        raise ValueError("Player not found for this socket")

    latest_round = (
        db.query(GameRound)
        .filter(GameRound.room_id == player_details.room_id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not latest_round or latest_round.status != RoundStatus.GUESSING:
        raise ValueError("Guessing phase is not active")

    round_player = find_round_player_by_player_id_and_round_id(
        db, player_details.player_id, latest_round.id
    )
    if round_player.role != PlayerRole.GUESSERS:
        raise ValueError("Only Guessers can submit a final guess")

    round_player.guess = guess_text
    db.commit()

    all_guessers = (
        db.query(RoundPlayer, Player.name)
        .join(Player, Player.id == RoundPlayer.player_id)
        .filter(
            RoundPlayer.round_id == latest_round.id,
            RoundPlayer.role == PlayerRole.GUESSERS,
            RoundPlayer.guess.isnot(None),
        )
        .all()
    )
    guesses_list = [
        {"player_id": rp.player_id, "name": name, "guess": rp.guess}
        for rp, name in all_guessers
        if rp.guess
    ]
    total_guessers = (
        db.query(RoundPlayer)
        .filter(
            RoundPlayer.round_id == latest_round.id,
            RoundPlayer.role == PlayerRole.GUESSERS,
        )
        .count()
    )
    all_submitted = total_guessers > 0 and len(guesses_list) >= total_guessers
    return player_details.room_code, guesses_list, all_submitted
