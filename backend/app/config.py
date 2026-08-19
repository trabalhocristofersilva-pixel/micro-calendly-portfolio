from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    secret_key: str = "change-me"
    database_url: str = "sqlite:///./micro_calendly.db"
    frontend_origin: str = "http://localhost:5173"
    session_cookie_name: str = "micro_calendly_session"
    session_max_age: int = 28800
    resend_api_key: str = ""
    email_from: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
