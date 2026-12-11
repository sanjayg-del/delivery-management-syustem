"""Tables + default admin + 100 menu items create pannum.
Usually `python setup_db.py` idha thaana run pannum."""
import os

from werkzeug.security import generate_password_hash

import config
from menu_data import MENU

with open(os.path.join(config.HERE, "schema.sql"), encoding="utf-8") as f:
    schema = f.read()

with config.connect() as conn:
    cur = conn.cursor()
    cur.execute(schema)

    cur.execute("SELECT id FROM users WHERE role='admin'")
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (name, phone, password, role) VALUES (%s,%s,%s,'admin')",
            ("Admin", "9999999999", generate_password_hash(config.INITIAL_ADMIN_PASSWORD)),
        )
        print(f"Default admin created -> phone: 9999999999 | password: {config.INITIAL_ADMIN_PASSWORD}")

    cur.execute("SELECT COUNT(*) AS n FROM menu_items")
    if cur.fetchone()["n"] == 0:
        cur.executemany(
            "INSERT INTO menu_items (name, category, price, emoji) VALUES (%s,%s,%s,%s)", MENU)
        print(f"{len(MENU)} menu items added")

print("Database ready!")
