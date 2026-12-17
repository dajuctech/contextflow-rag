from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    app_env: Literal["local", "test", "production"] = "local"
    tidb_host: str
    tidb_port: int = Field(default=4000, ge=1, le=65535)
    tidb_user: str
    tidb_password: SecretStr
    tidb_database: str = "contextflow"
    aws_region: str = ""
    aws_profile: str | None = None
    bedrock_text_model_id: str = ""
    embedding_model: Literal["sentence-transformers/all-MiniLM-L6-v2"] = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    embedding_dim: Literal[384] = 384
    # A real model commit, passed to the loader, not a label invented by this app.
    embedding_revision: str = Field(pattern=r"^[a-f0-9]{40}$")
    top_k: int = Field(default=5, ge=1, le=20)
    rrf_k: int = Field(default=60, ge=1, le=1000)
    context_byte_budget: int = Field(default=8000, ge=100, le=32000)
    model_context_tokens: int = Field(default=8192, ge=2048)
    max_output_tokens: int = Field(default=700, ge=1, le=4096)
    max_query_chars: int = Field(default=2000, ge=1, le=4000)
    max_file_bytes: int = Field(default=10_485_760, ge=1, le=10_485_760)
    rate_limit_per_minute: int = Field(default=30, ge=1, le=120)

    # .env values arrive as strings; coerce the one integer Literal so a copied
    # .env.example (EMBEDDING_DIM=384) validates instead of failing on "384" != 384.
    @field_validator("embedding_dim", mode="before")
    @classmethod
    def _coerce_embedding_dim(cls, value: object) -> object:
        return int(value) if isinstance(value, str) else value


@lru_cache
def get_settings() -> Settings:
    return Settings()
