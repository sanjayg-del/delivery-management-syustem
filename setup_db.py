"""Check Supabase connectivity. Run schema.sql in Supabase SQL Editor, then python init_db.py."""
import psycopg
from config import DATABASE_URL, validate_database_url
validate_database_url()
with psycopg.connect(DATABASE_URL, sslmode="require") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT version()")
        print("Connected:", cur.fetchone()[0].split(",")[0])
print("Connection OK. Next run schema.sql in Supabase SQL Editor, then python init_db.py.")
