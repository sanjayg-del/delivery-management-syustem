"""Run schema.sql in Supabase SQL Editor first, then run python init_db.py."""
import os
import psycopg
from psycopg.rows import dict_row
from werkzeug.security import generate_password_hash
from menu_data import MENU
from config import DATABASE_URL, validate_database_url
validate_database_url()
with psycopg.connect(DATABASE_URL, row_factory=dict_row, sslmode="require") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM users WHERE role='admin' LIMIT 1")
        if not cur.fetchone():
            password = os.environ.get("INITIAL_ADMIN_PASSWORD", "admin123")
            cur.execute("INSERT INTO users (name,phone,password,role) VALUES (%s,%s,%s,'admin')", ("Admin","9999999999",generate_password_hash(password)))
            print("Default admin created. Change password before public deployment.")
        cur.execute("SELECT COUNT(*) AS n FROM menu_items")
        if cur.fetchone()["n"] == 0:
            cur.executemany("INSERT INTO menu_items (name,category,price,emoji) VALUES (%s,%s,%s,%s)", MENU)
            print(f"{len(MENU)} menu items added.")
print("Supabase PostgreSQL ready.")
