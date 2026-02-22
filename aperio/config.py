from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APERIO_")

    database_url: str = "sqlite:///./aperio.db"
    llm_provider: str = "anthropic"
    llm_model: str = "claude-sonnet-4-5-20250929"
    anthropic_api_key: str = ""
    confidence_threshold_warn: float = 0.75
    confidence_threshold_block: float = 0.40
    tracker_interval_hours: int = 6
    host: str = "127.0.0.1"
    port: int = 3000


settings = Settings()
