from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "CHANGE_ME_SECRET_KEY"

    FITBIT_CLIENT_ID: str | None = None
    FITBIT_CLIENT_SECRET: str | None = None
    FITBIT_REDIRECT_URI: str = "http://127.0.0.1:8000/fitbit/callback"

settings = Settings()  # loads from env if present


