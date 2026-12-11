"""Menu-a fresh-ah 100 items (menu_data.py) vechu replace pannum.
Run: python seed_menu.py
Pazhaya orders safe - avanga items text-ah order kulla ye save aagirukku."""
import pymysql
import config
from menu_data import MENU

conn = pymysql.connect(**config.connect_args(), autocommit=True)
cur = conn.cursor()

# Menu table illana create pannum
cur.execute("""CREATE TABLE IF NOT EXISTS menu_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL DEFAULT 'Others',
    price DECIMAL(10,2) NOT NULL,
    emoji VARCHAR(10) DEFAULT '🍽️',
    available BOOLEAN DEFAULT TRUE
) DEFAULT CHARSET=utf8mb4""")
# Emoji (🍗🥞) save aaga utf8mb4 venum - pazhaya table-a convert pannum
cur.execute("ALTER TABLE menu_items CONVERT TO CHARACTER SET utf8mb4")

cur.execute("DELETE FROM menu_items")
cur.executemany(
    "INSERT INTO menu_items (name, category, price, emoji, available) VALUES (%s,%s,%s,%s,1)",
    MENU,
)
cur.execute("SELECT category, COUNT(*) FROM menu_items GROUP BY category")
for cat, n in cur.fetchall():
    print(f"  {cat}: {n} items")
conn.close()
print(f"Menu ready: {len(MENU)} items. Browser la /order refresh pannunga.")
