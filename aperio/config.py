from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APERIO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./aperio.db"
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o"
    openai_api_key: str = ""
    confidence_threshold_warn: float = 0.75
    confidence_threshold_block: float = 0.40
    tracker_interval_hours: int = 6
    resumes_dir: str = "./resumes"
    browserbase_api_key: str = ""
    browserbase_project_id: str = ""
    host: str = "127.0.0.1"
    port: int = 3001


settings = Settings()
