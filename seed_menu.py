"""Menu-a fresh-ah 100 items (menu_data.py) vechu replace pannum.
Run: python seed_menu.py
Pazhaya orders safe - avanga items text-ah order kulla ye save aagirukku."""
import pymysql
import config
from menu_data import MENU

conn = pymysql.connect(host=config.DB_HOST, user=config.DB_USER,
                       password=config.DB_PASSWORD, database=config.DB_NAME,
                       autocommit=True)
cur = conn.cursor()
cur.execute("DELETE FROM menu_items")
cur.executemany(
    "INSERT INTO menu_items (name, category, price, emoji) VALUES (%s,%s,%s,%s)",
    MENU,
)
conn.close()
print(f"Menu ready: {len(MENU)} items")
