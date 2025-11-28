"""Configuration settings for the application."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    mongo_uri: str = "mongodb://localhost:27017/agentic_volunteer"
    database_name: str = "agentic_volunteer"
    
    # JWT Authentication settings
    jwt_secret_key: str = "your-secret-key-change-in-production-use-env-var"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    
    # Twilio SMS settings (optional)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""
    
    # Twilio WhatsApp settings (optional)
    twilio_whatsapp_from: str = "whatsapp:+14155238886"  # Default Twilio WhatsApp sandbox number
    
    # Redis/Celery settings
    redis_url: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

