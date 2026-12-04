from app.model.game_round import GameRound
from app.model.player import Player, PlayerRole
from app.model.round_player import RoundPlayer
from app.schema.round_player import CreateRoundPlayer
from sqlalchemy.orm import Session


def create_round_player(db: Session, data: CreateRoundPlayer):

    request: CreateRoundPlayer = CreateRoundPlayer.model_validate(data)

    existing_round = (
        db.query(GameRound).filter(GameRound.id == request.round_id).first()
    )
    if existing_round is None:
        raise ValueError("Round does not exist")

    player_data = request.model_dump(exclude={"round_id","sid"})
    new_player = RoundPlayer(round_id=existing_round.id, **player_data)

    db.add(new_player)
    db.flush()

    return new_player


def find_round_players(db: Session, round_id: int):

    round_players = db.query(RoundPlayer).filter(RoundPlayer.round_id == round_id).all()
    return round_players


def switch_round_players(db: Session, round_id: int, room_id:int,previous_round_id:int=None):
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
