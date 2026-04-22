from pathlib import Path

from pydantic_settings import BaseSettings

ROOT = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    SECRET_KEY: str="mysecretkey"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # MAIL_USERNAME: str        # your Gmail address
    # MAIL_PASSWORD: str        # Gmail App Password (16 chars)
    # MAIL_FROM: str            # sender email shown in inbox
    # MAIL_FROM_NAME: str       # display name "Assets Management"
    # MAIL_SERVER: str = "smtp.gmail.com"
    # MAIL_PORT: int = 587   
    
   
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
