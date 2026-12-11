"""Supabase PostgreSQL configuration."""
import os
from urllib.parse import urlparse
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key")
def validate_database_url():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL missing. Add your Supabase PostgreSQL connection URI.")
    parsed = urlparse(DATABASE_URL)
    if parsed.scheme not in ("postgres", "postgresql") or not parsed.hostname:
        raise RuntimeError("DATABASE_URL must be a valid PostgreSQL connection URI.")
