"""
Application configuration settings
Loads environment variables and sets up application constants
"""

from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict
from typing import List, Union, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"  # Ignore extra environment variables (like VITE_API_URL for frontend)
    )
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./lungscan.db"  # SQLite database file
    
    # JWT settings
    JWT_SECRET_KEY: str = "184iWzWIGqOYbZs9TQrbLUUslx8NdUjUVMJkZ__z1x7opVpiqm1vvo1AI4YDiiu7cBEGs0-j-O4DTukKY1mubA"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 120  # 2 hours
    
    # Model settings (placeholder for future model implementation)
    # NOTE: Models will be in the project root 'model/' directory (NOT backend/app/models/)
    # The 'backend/app/models/' directory is for database models (SQLAlchemy), not ML models
    MODEL_PATH: str = "./model"  # Path to directory containing model files (resolves to project_root/model/)
    # TODO: Add your model-specific settings here when implementing models
    
    # File upload settings
    UPLOAD_DIR: str = "uploads"  # Directory for uploaded CT scans
    GRADCAM_DIR: str = "static/gradcam_outputs"  # Directory for Grad-CAM visualizations
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB max file size
    ALLOWED_EXTENSIONS: Union[str, List[str]] = [".jpg", ".jpeg", ".png", ".dcm", ".dicom"]
    
    # CORS settings
    CORS_ORIGINS: Union[str, List[str]] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # SMS/Twilio settings (optional - SMS disabled if not configured)
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None  # Twilio phone number in E.164 format (e.g., +1234567890)
    
    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @field_validator('ALLOWED_EXTENSIONS', mode='before')
    @classmethod
    def parse_allowed_extensions(cls, v):
        if isinstance(v, str):
            return [ext.strip() for ext in v.split(",")]
        return v

# Create settings instance
settings = Settings()

# Resolve model path relative to backend directory
# MODEL_PATH="./model" resolves to: project_root/model/ (where model files will be stored)
if not os.path.isabs(settings.MODEL_PATH):
    backend_dir = Path(__file__).parent.parent.parent  # backend/
    settings.MODEL_PATH = str(backend_dir.parent / settings.MODEL_PATH)  # project_root/model/

# Resolve upload directory relative to backend directory
if not os.path.isabs(settings.UPLOAD_DIR):
    backend_dir = Path(__file__).parent.parent.parent
    settings.UPLOAD_DIR = str(backend_dir / settings.UPLOAD_DIR)

# Resolve Grad-CAM directory relative to backend directory
if not os.path.isabs(settings.GRADCAM_DIR):
    backend_dir = Path(__file__).parent.parent.parent
    settings.GRADCAM_DIR = str(backend_dir / settings.GRADCAM_DIR)

