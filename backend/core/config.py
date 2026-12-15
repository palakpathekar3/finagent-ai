from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    internal_api_key: SecretStr | None = None


    cors_origins: str = (
        "http://localhost:3000,"
        "http://127.0.0.1:3000"
    )

    @property
    def allowed_origins(self) -> list[str]:
        origins = [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

        if "*" in origins:
            raise ValueError(
                "Wildcard CORS origins are not allowed."
            )

        return origins


    app_name: str = "FinAgent AI"
    app_env: str = "development"
    debug: bool = False

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "finagent_db"
    db_user: str = "finagent_user"
    db_password: SecretStr
    db_sslmode: str = "prefer"
    db_sslrootcert: str | None = None
    db_pool_size: int = Field(default=5, gt=0)
    db_max_overflow: int = Field(default=10, ge=0)


    llm_provider: str = "gemini"
    gemini_api_key: SecretStr | None = None
    llm_model: str = "gemini-3.1-flash-lite"

    llm_temperature: float = Field(
        default=0.2, ge=0, le=2
    )

    llm_max_output_tokens: int = Field(
        default=2048, gt=0
    )

    llm_timeout_seconds: int = Field(
        default=60, gt=0
    )


    embedding_model: str = "gemini-embedding-001"
    embedding_dimension: int = Field(default=3072, gt=0)
    embedding_batch_size: int = Field(default=10, gt=0)

    rag_top_k: int = Field(default=5, gt=0)

    qdrant_collection: str = "finagent_knowledge_base"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        query = {"sslmode": self.db_sslmode}

        if self.db_sslrootcert:
            query["sslrootcert"] = self.db_sslrootcert

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
            query=query,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
