import os
from typing import List

from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

class Settings(BaseModel):
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_user: str = os.getenv("DB_USER", "root")
    db_password: str = os.getenv("DB_PASSWORD", "root")
    db_name: str = os.getenv("DB_NAME", "face_recognition_system")

    # CORS
    cors_origins_raw: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")

    # Encryption
    encryption_enabled: bool = os.getenv("ENCRYPTION_ENABLED", "true").lower() in ("1", "true", "yes")
    encryption_key_path: str | None = os.getenv("ENCRYPTION_KEY_PATH", None)

    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.cors_origins_raw.split(",") if o.strip()]

settings = Settings()
