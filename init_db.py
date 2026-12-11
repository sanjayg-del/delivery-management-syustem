"""Run once: python init_db.py
Tables create pannum + default admin create pannum."""
import pymysql
from werkzeug.security import generate_password_hash
import os
import config

HERE = os.path.dirname(os.path.abspath(__file__))

conn = pymysql.connect(**config.connect_args(with_db=False), autocommit=True)
cur = conn.cursor()

with open(os.path.join(HERE, "schema.sql"), encoding="utf-8") as f:
    for stmt in f.read().split(";"):
        lines = [l for l in stmt.splitlines() if not l.strip().startswith("--")]
        sql = "\n".join(lines).strip()
        if sql:
            cur.execute(sql)

cur.execute("SELECT id FROM users WHERE role='admin'")
if not cur.fetchone():
    cur.execute(
        "INSERT INTO users (name, phone, password, role) VALUES (%s,%s,%s,'admin')",
        ("Admin", "9999999999", generate_password_hash("admin123")),
    )
    print("Default admin created -> phone: 9999999999 | password: admin123")

# Menu empty-ah irundha 100 items add pannum (menu_data.py)
from menu_data import MENU
cur.execute("SELECT COUNT(*) FROM menu_items")
if cur.fetchone()[0] == 0:
    cur.executemany(
        "INSERT INTO menu_items (name, category, price, emoji) VALUES (%s,%s,%s,%s)",
        MENU,
    )
    print(f"{len(MENU)} menu items added")

conn.close()
print("Database ready!")
