import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "DEV"
    api_card_assistant_token: str
    allowed_origins: str = "*"

    gemini_api_key: str
    google_cloud_project: str | None = None
    google_cloud_location: str = "europe-west4"
    otel_service_name: str = "api-card-assistant"
    bq_dataset_id: str | None = None
    bq_table_name: str | None = None
    bq_location: str = "EU"

    @property
    def is_prod(self) -> bool:
        return self.env == "PRD"

    @property
    def allowed_origins_list(self) -> list[str]:
        if self.allowed_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",")]


settings = Settings()

os.environ["GEMINI_API_KEY"] = settings.gemini_api_key
