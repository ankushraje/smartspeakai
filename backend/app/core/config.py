from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "SpeakSmart AI"
    database_url: str = "postgresql+psycopg://USER:PASSWORD@127.0.0.1:5432/speaksmart"
    test_database_url: str = "postgresql+psycopg://USER:PASSWORD@127.0.0.1:5432/speaksmart_test"
    cors_origins: str = "http://127.0.0.1:8080,http://localhost:8080"

    auth_provider: str = "mock"
    mock_auth_secret: str = ""
    firebase_project_id: str = ""
    firebase_credentials_path: str = ""

    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model_low_cost: str = ""
    llm_model_capable: str = ""
    stt_provider: str = "mock"
    stt_api_key: str = ""
    storage_provider: str = "mock"
    storage_bucket: str = ""
    payment_provider: str = "mock"
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    @field_validator("app_env", "auth_provider", "llm_provider", "stt_provider", "storage_provider", "payment_provider")
    @classmethod
    def _lower(cls, value: str) -> str:
        return value.strip().lower()

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    def validate_runtime(self) -> None:
        if self.auth_provider not in {"mock", "firebase"}:
            raise RuntimeError("AUTH_PROVIDER must be mock or firebase.")
        if self.is_production and self.auth_provider == "mock":
            raise RuntimeError("Mock authentication cannot run when APP_ENV=production.")
        if self.auth_provider == "mock" and len(self.mock_auth_secret) < 16:
            raise RuntimeError("MOCK_AUTH_SECRET must be set to a local development secret of at least 16 characters.")
        if self.auth_provider == "firebase" and not (self.firebase_project_id and self.firebase_credentials_path):
            raise RuntimeError(
                "Firebase Authentication is selected, but FIREBASE_PROJECT_ID and FIREBASE_CREDENTIALS_PATH are not set."
            )
        for name, value in {
            "LLM_PROVIDER": self.llm_provider,
            "STT_PROVIDER": self.stt_provider,
            "STORAGE_PROVIDER": self.storage_provider,
            "PAYMENT_PROVIDER": self.payment_provider,
        }.items():
            if value != "mock":
                raise RuntimeError(
                    f"{name}={value} is not available in Phase 1. Leave it as mock until that provider is implemented."
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()
