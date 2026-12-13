from app.schema.sentence import EmbedData, GuessData
from fastembed import TextEmbedding
from typing import List
import numpy as np

embedding_model = TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")


def cosine_similarity(guess_embeddings, sentence_embedding):
    similarities = np.dot(guess_embeddings, sentence_embedding) / (
        np.linalg.norm(guess_embeddings, axis=1) * np.linalg.norm(sentence_embedding)
    )

    return similarities


def generate_guessing_score(data: EmbedData) -> List[GuessData]:
    if not data.guess_data:
        return []

    sentence_embedding = np.array(list(embedding_model.embed([data.sentence]))[0])
    guess_embeddings = np.array(
        list(embedding_model.embed([p.guess for p in data.guess_data]))
    )
    similarities = cosine_similarity(guess_embeddings, sentence_embedding)
    for player, score in zip(data.guess_data, similarities):
        calibrated = ((float(score) - 0.25) / (0.80 - 0.25)) * 100
        player.guess_score = int(round(max(0.0, min(100.0, calibrated))))
    return data.guess_data
