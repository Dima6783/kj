from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Academic Management System"
    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    jwt_secret: str = "CHANGE_ME_IN_PRODUCTION"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8
    default_locale: str = "tr"
    cors_origins: list[str] = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()
