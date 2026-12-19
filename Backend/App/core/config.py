from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "JobRadar API"
    database_url: str = "sqlite:///./jobradar.db"
    ai_api_key: str | None = None
    ai_model: str = "gpt-4o-mini"
    n8n_webhook_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()