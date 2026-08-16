import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BASE_DIR.parent

class Settings(BaseModel):
    PROJECT_NAME: str = "Deep Image Steganography Backend"
    API_V1_STR: str = "/api"
    
    SECRET_KEY: str = "your-super-secret-key-change-in-production-0123456789"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    BASE_DIR: Path = BASE_DIR
    PROJECT_ROOT: Path = PROJECT_ROOT
    MODELS_DIR: Path = BASE_DIR / "models"
    UPLOADS_DIR: Path = BASE_DIR / "uploads"
    OUTPUTS_DIR: Path = BASE_DIR / "outputs"

    COVER_UPLOADS_DIR: Path = BASE_DIR / "uploads" / "cover"
    SECRET_UPLOADS_DIR: Path = BASE_DIR / "uploads" / "secret"
    STEGO_UPLOADS_DIR: Path = BASE_DIR / "uploads" / "stego"
    DECODED_UPLOADS_DIR: Path = BASE_DIR / "uploads" / "decoded"

    DATABASE_URL: str = os.environ["DATABASE_URL"]
    
    ALLOWED_EXTENSIONS: set = {".png", ".jpg", ".jpeg"}
    ALLOWED_MIME_TYPES: set = {"image/png", "image/jpeg", "image/jpg"}
    MAX_FILE_SIZE_BYTES: int = 20 * 1024 * 1024  # 20 MB
    
    SUPPORTED_RESOLUTIONS: dict = {
        "64x64": (64, 64),
        "128x128": (128, 128),
        "256x256": (256, 256),
        "64": (64, 64),
        "128": (128, 128),
        "256": (256, 256),
    }

    class Config:
        arbitrary_types_allowed = True


settings = Settings()

for d in [settings.UPLOADS_DIR, settings.OUTPUTS_DIR, settings.COVER_UPLOADS_DIR, settings.SECRET_UPLOADS_DIR, settings.STEGO_UPLOADS_DIR, settings.DECODED_UPLOADS_DIR]:
    os.makedirs(d, exist_ok=True)
