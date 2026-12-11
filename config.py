"""Settings - ella values-um environment variables la irundhu varum.

- Unga computer la: `python setup_db.py` run panna, .env file create aagum
  (.env GitHub ku pogaadhu - .gitignore la irukku).
- Vercel la: Project -> Settings -> Environment Variables la
  DATABASE_URL, SECRET_KEY podunga.
"""
import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_dotenv(path=os.path.join(HERE, ".env")):
    """.env file irundha padikum (local ku mattum). Already set aana env var-a maathadhu."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()

# Supabase "Transaction pooler" URL (port 6543). Vercel-Supabase integration
# POSTGRES_URL nu podum - adhuvum ok.
DATABASE_URL = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL") or ""
SECRET_KEY = os.environ.get("SECRET_KEY") or "change-this-secret-key"
INITIAL_ADMIN_PASSWORD = os.environ.get("INITIAL_ADMIN_PASSWORD") or "admin123"
TIMEZONE = "Asia/Kolkata"  # "Today's orders" IST la count aaganum

# libpq purinjikura URL options mattum vechukrom (matha tools serkura extra
# options-a psycopg reject pannidum)
_ALLOWED_PARAMS = {"sslmode", "sslrootcert", "connect_timeout", "application_name", "options"}


class NotConfigured(Exception):
    pass


def clean_url(url):
    parts = urlsplit(url.strip())
    params = [(k, v) for k, v in parse_qsl(parts.query) if k in _ALLOWED_PARAMS]
    host = parts.hostname or ""
    if host not in ("localhost", "127.0.0.1") and not any(k == "sslmode" for k, _ in params):
        params.append(("sslmode", "require"))  # Supabase ku SSL venum
    scheme = "postgresql" if parts.scheme in ("postgres", "postgresql") else parts.scheme
    return urlunsplit((scheme, parts.netloc, parts.path, urlencode(params), ""))


def connect(url=None):
    import psycopg
    from psycopg.rows import dict_row

    url = url or DATABASE_URL
    if not url:
        raise NotConfigured("DATABASE_URL set pannala")
    # prepare_threshold=None: Supabase transaction pooler prepared statements support pannadhu
    return psycopg.connect(clean_url(url), autocommit=True, prepare_threshold=None,
                           row_factory=dict_row, connect_timeout=10)
