from pydantic_settings import BaseSettings, SettingsConfigDict

# This file keeps the app settings in one place.
# The rest of the backend reads config from here.


class Settings(BaseSettings):
    app_name: str = "AgentOps API"
    app_env: str = "development"
    database_url: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # The backend reads a shared local .env file, so provider smoke-test
        # variables must be ignored here instead of failing app startup.
        extra="ignore",
    )


settings = Settings()
