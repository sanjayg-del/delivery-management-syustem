"""Database settings.
- Unga computer la (local): `python setup_db.py` run panna, password
  local_settings.py la save aagum (adhu GitHub ku pogaadhu).
- Vercel la: Project Settings -> Environment Variables la DB_HOST, DB_PORT,
  DB_USER, DB_PASSWORD, DB_NAME, DB_SSL, SECRET_KEY podunga.
Environment variable irundha adhu dhaan first."""
import os

try:
    import local_settings as _local
except ImportError:
    _local = None


def _get(name, default):
    value = os.environ.get(name)
    if value not in (None, ""):
        return value
    return getattr(_local, name, default)


DB_HOST = _get("DB_HOST", "localhost")
DB_PORT = int(_get("DB_PORT", 3306))
DB_USER = _get("DB_USER", "root")
DB_PASSWORD = _get("DB_PASSWORD", "")
DB_NAME = _get("DB_NAME", "delivery_db")
# Cloud database (TiDB) ku SSL venum -> DB_SSL=true
DB_SSL = str(_get("DB_SSL", "false")).lower() in ("1", "true", "yes")

SECRET_KEY = _get("SECRET_KEY", "change-this-secret-key")


def connect_args(with_db=True):
    """pymysql.connect(**connect_args()) - ella file-um idha dhaan use pannum."""
    args = dict(host=DB_HOST, port=DB_PORT, user=DB_USER,
                password=DB_PASSWORD, charset="utf8mb4")
    if with_db:
        args["database"] = DB_NAME
    if DB_SSL:
        import certifi
        args.update(ssl_ca=certifi.where(), ssl_verify_cert=True,
                    ssl_verify_identity=True)
    return args
