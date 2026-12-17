import json
import math
from functools import lru_cache

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.exceptions import IngestionError


def validate_vector(vector: list[float], dimension: int = 384) -> list[float]:
    if len(vector) != dimension or not all(math.isfinite(v) for v in vector):
        raise ValueError("Invalid embedding dimension or non-finite value")
    if not any(v != 0 for v in vector):
        raise ValueError("Zero vector is invalid for cosine distance")
    return vector


@lru_cache
def get_model():
    # Lazy import: offline unit tests and health checks do not download a model.
    from sentence_transformers import SentenceTransformer

    settings = get_settings()
    return SentenceTransformer(
        settings.embedding_model, revision=settings.embedding_revision, trust_remote_code=False
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    model = get_model()
    # SentenceTransformer otherwise silently truncates texts longer than max_seq_length.
    tokens = model.tokenizer(texts, truncation=False, add_special_tokens=True)["input_ids"]
    if any(len(ids) > model.max_seq_length for ids in tokens):
        raise IngestionError(
            "Text exceeds embedding token limit; reduce chunk size or shorten query"
        )
    vectors = model.encode(texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    result = [validate_vector(vector.tolist()) for vector in vectors]
    if len(result) != len(texts):
        raise IngestionError("Embedder returned the wrong number of vectors")
    return result


def embed_query(query: str) -> list[float]:
    return embed_texts([query])[0]


def to_vector_literal(vector: list[float]) -> str:
    return json.dumps(validate_vector(vector), allow_nan=False, separators=(",", ":"))
