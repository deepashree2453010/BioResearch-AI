from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL

@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL)

def embed_texts(texts: list[str]) -> np.ndarray:
    if not texts:
        raise ValueError("Cannot embed an empty list.")
    vectors = get_embedding_model().encode(texts, convert_to_numpy=True,
        normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors, dtype="float32")
