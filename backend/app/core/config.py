import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Content Detection Tool"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/ai_detector")
    
    # Model Names (Hugging Face)
    TEXT_MODEL: str = "Hello-SimpleAI/chatgpt-detector-roberta"
    IMAGE_MODEL: str = "umm-maybe/AI-image-detector"
    # Audio model might need a custom classifier or a specific fine-tuned one
    # For now, we'll placeholder a robust transformer
    AUDIO_MODEL: str = "facebook/wav2vec2-base-960h"

    class Config:
        case_sensitive = True

settings = Settings()
