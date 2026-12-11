"""Seed menu only if empty. Run: python seed_menu.py"""
import psycopg
from config import DATABASE_URL, validate_database_url
from menu_data import MENU
validate_database_url()
with psycopg.connect(DATABASE_URL, sslmode="require") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM menu_items")
        if cur.fetchone()[0] == 0:
            cur.executemany("INSERT INTO menu_items (name,category,price,emoji,available) VALUES (%s,%s,%s,%s,TRUE)", MENU)
            print(f"Inserted {len(MENU)} menu items.")
        else:
            print("Menu already has data; no changes made.")
