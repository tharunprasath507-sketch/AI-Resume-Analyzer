import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
load_dotenv(BACKEND_DIR / ".env")

APP_ENV = os.getenv("APP_ENV", "development")
configured_secret = os.getenv("SECRET_KEY")
if APP_ENV == "production" and (not configured_secret or configured_secret == "replace-this-with-a-long-random-secret"):
    raise RuntimeError("Set a unique SECRET_KEY before running in production.")
SECRET_KEY = configured_secret or secrets.token_urlsafe(48)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'data' / 'resume_analyzer.db').as_posix()}")
CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()]
MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", str(5 * 1024 * 1024)))
ACCESS_TOKEN_MINUTES = 60 * 12
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COOKIE_SECURE = APP_ENV == "production"

if not os.getenv("SECRET_KEY"):
    import warnings

    warnings.warn("SECRET_KEY is not set; a temporary key is being used for this process.", RuntimeWarning, stacklevel=1)
