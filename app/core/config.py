from pydantic import BaseSettings, Field, PostgresDsn, validator


class Settings(BaseSettings):
    app_name: str = Field(default="Inmobiliaria Chat API")
    debug: bool = Field(default=False)
    secret_key: str = Field(..., env="SECRET_KEY")
    access_token_expire_minutes: int = Field(
        default=60 * 24, env="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    cors_allow_origins: list[str] = Field(
        default_factory=lambda: ["*"], env="CORS_ALLOW_ORIGINS"
    )
    database_url: PostgresDsn = Field(
        default="postgresql+psycopg2://postgres:postgres@db:5432/inmobiliaria",
        env="DATABASE_URL",
    )

    @validator("cors_allow_origins", pre=True)
    def split_origins(cls, value):  # type: ignore[no-untyped-def]
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> Settings:
    return Settings()
