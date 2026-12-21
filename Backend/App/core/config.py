import importlib


try:
    pydantic_settings = importlib.import_module("pydantic_settings")
    BaseSettings = pydantic_settings.BaseSettings
    SettingsConfigDict = getattr(pydantic_settings, "SettingsConfigDict", lambda **values: values)
except ImportError:
    try:
        pydantic = importlib.import_module("pydantic")
        BaseSettings = pydantic.BaseSettings

        def SettingsConfigDict(**values):
            return values
    except ImportError:
        BaseSettings = object

        def SettingsConfigDict(**values):
            return values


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

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
