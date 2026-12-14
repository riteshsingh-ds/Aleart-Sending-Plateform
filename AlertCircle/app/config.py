from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AlertCircle"
    app_secret: str = "INSECURE-CHANGE-ME"
    database_url: str = "sqlite:///./alertcircle.db"
    access_token_minutes: int = 720
    admin_email: str = "admin@example.com"
    admin_password: str = "ChangeMe-Immediately-123!"
    public_base_url: str = "http://localhost:8000"
    firebase_credentials: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_number: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

settings = Settings()
