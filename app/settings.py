from pydantic_settings import BaseSettings
from pydantic import BaseModel
import os

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "sgfollo"
    JWT_SECRET: str = "change_this_secret"
    JWT_EXPIRES_MIN: int = 10080  # 7 days
    ADMIN_EMAIL: str = "haedir92h@gmail.com"
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"
    UPLOAD_DIR: str = "uploads"

settings = Settings(_env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)