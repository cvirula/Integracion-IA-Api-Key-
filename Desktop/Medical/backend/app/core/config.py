import os
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv
from pydantic import BaseModel


# Cargamos backend/.env independientemente del directorio desde donde se ejecute uvicorn.
_backend_root = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_backend_root / ".env", override=False)


class Settings(BaseModel):
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Comma-separated list, e.g. "http://localhost:3000,http://127.0.0.1:3000"
    cors_origins: List[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
        if origin.strip()
    ]

    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(5 * 1024 * 1024)))


settings = Settings()

# Si el usuario no pegó su key y quedó el placeholder, tratamos como "no configurado"
if settings.openai_api_key and "PASTE_YOUR_OPENAI_KEY_HERE" in settings.openai_api_key:
    settings.openai_api_key = None

