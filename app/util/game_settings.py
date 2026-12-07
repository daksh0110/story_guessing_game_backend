from datetime import timedelta
from app.schema.room import Difficulty as RoomDifficulty

GAME_START_COUNTDOWN_MS = 5000

GAME_TIME_MS: dict[RoomDifficulty, int] = {
    RoomDifficulty.EASY: 90000,
    RoomDifficulty.MEDIUM: 75000,
    RoomDifficulty.HARD: 60000,
}

GAME_GUESSING_TIME = 60000


def get_game_time(difficulty: RoomDifficulty) -> timedelta:
    return timedelta(milliseconds=GAME_TIME_MS[difficulty])
