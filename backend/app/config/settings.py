from pydantic_settings import BaseSettings, SettingsConfigDict

# This file keeps the app settings in one place.
# The rest of the backend reads config from here.


class Settings(BaseSettings):
    app_name: str = "AgentOps API"
    app_env: str = "development"
    database_url: str
    cors_allow_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allow_origins.split(",")
            if origin.strip()
        ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # The backend reads a shared local .env file, so provider smoke-test
        # variables must be ignored here instead of failing app startup.
        extra="ignore",
    )


settings = Settings()
