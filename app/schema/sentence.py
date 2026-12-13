from pydantic import BaseModel


class GuessData(BaseModel):
    player_id: int
    guess: str
    guess_score: float | None = None


class EmbedData(BaseModel):
    sentence: str
    guess_data: list[GuessData]
