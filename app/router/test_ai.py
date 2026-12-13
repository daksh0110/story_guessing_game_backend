from fastapi import APIRouter

from app.schema.response import ApiResponse
from app.schema.sentence import EmbedData, GuessData
from app.service.sentence_transformer_service import generate_guessing_score

router = APIRouter(prefix="/test", tags=["Test"])


@router.post("/embed", response_model=ApiResponse[list[GuessData]])
def test_embed(data: EmbedData):
    scored_guesses = generate_guessing_score(data)
    return ApiResponse[list[GuessData]](
        success=True,
        message="Guesses scored successfully",
        data=scored_guesses,
    )
