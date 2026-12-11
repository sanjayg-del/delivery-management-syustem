"""Menu-a fresh-ah 100 items (menu_data.py) vechu replace pannum.
Run: python seed_menu.py
Pazhaya orders safe - avanga items text-ah order kulla ye save aagirukku."""
import config
from menu_data import MENU

with config.connect() as conn:
    cur = conn.cursor()
    with conn.transaction():
        cur.execute("DELETE FROM menu_items")
        cur.executemany(
            "INSERT INTO menu_items (name, category, price, emoji) VALUES (%s,%s,%s,%s)", MENU)
    cur.execute("SELECT category, COUNT(*) AS n FROM menu_items GROUP BY category ORDER BY category")
    for row in cur.fetchall():
        print(f"  {row['category']}: {row['n']} items")

print(f"Menu ready: {len(MENU)} items. Browser la /order refresh pannunga.")
