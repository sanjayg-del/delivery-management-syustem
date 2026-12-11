from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify, g)
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
import config
from menu_data import CATEGORY_ORDER

# Static files public/static la - Vercel adha CDN la serve pannum,
# local la Flask serve pannum. Rendu edathula-um URL /static/... dhaan.
app = Flask(__name__, static_folder="public/static", static_url_path="/static")
app.secret_key = config.SECRET_KEY

# Breakfast -> Lunch -> Dinner order la varanum, matha categories kadaisila
_cats = ",".join(f"'{c}'" for c in CATEGORY_ORDER)
MENU_ORDER = f"ORDER BY FIELD(category,{_cats})=0, FIELD(category,{_cats}), category, name"

STATUSES = ["Pending", "Assigned", "Picked Up", "Out for Delivery", "Delivered"]


# ---------- DB helpers ----------
def get_db():
    if "db" not in g:
        g.db = pymysql.connect(**config.connect_args(), autocommit=True,
                               cursorclass=pymysql.cursors.DictCursor)
    return g.db


@app.errorhandler(pymysql.err.OperationalError)
def db_error(e):
    # Periya traceback ku badhila simple message
    if e.args and e.args[0] == 1045:
        msg = "MySQL password thappu. Terminal la <b>python setup_db.py</b> run pannunga."
    elif e.args and e.args[0] == 2003:
        msg = "MySQL server odala. XAMPP / MySQL service start pannunga."
    elif e.args and e.args[0] == 1049:
        msg = "Database innum create aagala. <b>python setup_db.py</b> run pannunga."
    else:
        msg = f"Database error: {e}"
    return (f"<div style='font-family:sans-serif;max-width:560px;margin:60px auto;padding:24px;"
            f"border-radius:12px;background:#fdecea;color:#c0392b'><h2>⚠️ Database connect aagala</h2>"
            f"<p style='margin-top:10px'>{msg}</p>"
            f"<p style='margin-top:10px;color:#555'>Apram Flask-a Ctrl+C potu thirumba start pannunga.</p></div>", 500)


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db:
        db.close()


def query(sql, args=(), one=False):
    cur = get_db().cursor()
    cur.execute(sql, args)
    rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    cur = get_db().cursor()
    cur.execute(sql, args)
    return cur.lastrowid


# ---------- Auto assign ----------
def auto_assign():
    """Pending orders-a free-ah irukura delivery boys ku assign pannum.
    Free = kaila Delivered aagadha order edhuvum illa.
    Romba neram free-ah irukuravan ku first (last delivery time vechu).
    Free boy illana order 'Pending' la ye irukum - yaaraavadhu deliver
    panni mudichadhum thaana avanuku pogum."""
    assigned = []
    # Rendu request ore time la vandha ore boy ku rendu order poga koodadhu
    try:
        query("SELECT GET_LOCK('auto_assign', 5)")
    except pymysql.err.MySQLError:
        pass  # Lock support illadha DB-na lock illama continue
    try:
        while True:
            order = query("""SELECT id FROM orders WHERE status='Pending'
                             ORDER BY id LIMIT 1""", one=True)
            if not order:
                break
            boy = query("""SELECT u.id, u.name FROM users u
                WHERE u.role='delivery' AND NOT EXISTS (
                    SELECT 1 FROM orders o
                    WHERE o.assigned_to=u.id AND o.status<>'Delivered')
                ORDER BY (SELECT MAX(o2.updated_at) FROM orders o2
                          WHERE o2.assigned_to=u.id), u.id
                LIMIT 1""", one=True)
            if not boy:
                break
            execute("""UPDATE orders SET assigned_to=%s, status='Assigned'
                       WHERE id=%s AND status='Pending'""", (boy["id"], order["id"]))
            assigned.append((order["id"], boy["name"]))
    finally:
        try:
            query("SELECT RELEASE_LOCK('auto_assign')")
        except pymysql.err.MySQLError:
            pass
    return assigned


def flash_assigned(assigned):
    for oid, name in assigned:
        flash(f"Order #{oid} automatic-ah {name} ku assign aachu", "success")


# ---------- Login check decorator ----------
def login_required(role):
    def wrapper(fn):
        @wraps(fn)
        def inner(*a, **kw):
            if session.get("role") != role:
                flash("Please login first", "error")
                return redirect(url_for("login"))
            return fn(*a, **kw)
        return inner
    return wrapper


# ---------- Auth ----------
@app.route("/")
def home():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    if session.get("role") == "delivery":
        return redirect(url_for("delivery_dashboard"))
    return redirect(url_for("order_page"))  # Customer ku menu dhaan home page


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form["phone"].strip()
        password = request.form["password"]
        user = query("SELECT * FROM users WHERE phone=%s", (phone,), one=True)
        if user and check_password_hash(user["password"], password):
            session.update(user_id=user["id"], name=user["name"], role=user["role"])
            return redirect(url_for("home"))
        flash("Wrong phone number or password", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- Admin ----------
@app.route("/admin")
@login_required("admin")
def admin_dashboard():
    status_filter = request.args.get("status", "")
    sql = """SELECT o.*, u.name AS boy_name FROM orders o
             LEFT JOIN users u ON o.assigned_to = u.id"""
    args = ()
    if status_filter in STATUSES:
        sql += " WHERE o.status=%s"
        args = (status_filter,)
    orders = query(sql + " ORDER BY o.id DESC", args)

    stats = query("""SELECT
        COUNT(*) AS total,
        SUM(status='Delivered') AS delivered,
        SUM(status<>'Delivered') AS pending,
        COALESCE(SUM(CASE WHEN payment_received THEN amount END),0) AS collected
        FROM orders WHERE DATE(created_at)=CURDATE()""", one=True)

    boys = query("""SELECT u.id, u.name, u.phone,
        SUM(o.status IS NOT NULL AND o.status<>'Delivered') AS active
        FROM users u LEFT JOIN orders o ON o.assigned_to=u.id
        WHERE u.role='delivery' GROUP BY u.id ORDER BY u.name""")

    return render_template("admin_dashboard.html", orders=orders, stats=stats,
                           boys=boys, statuses=STATUSES, status_filter=status_filter)


@app.route("/admin/order/add", methods=["GET", "POST"])
@login_required("admin")
def add_order():
    if request.method == "POST":
        f = request.form
        oid = execute(
            """INSERT INTO orders (customer_name, address, phone, items, amount)
               VALUES (%s,%s,%s,%s,%s)""",
            (f["customer_name"], f["address"], f["phone"], f["items"], f["amount"]),
        )
        flash(f"Order #{oid} created! Customer ku indha ID kudunga track panna.", "success")
        assigned = auto_assign()
        flash_assigned(assigned)
        if not assigned:
            flash("Free delivery boy yaarum illa - order Pending la irukku", "error")
        return redirect(url_for("admin_dashboard"))
    return render_template("add_order.html")


@app.route("/admin/assign/<int:order_id>", methods=["POST"])
@login_required("admin")
def assign_order(order_id):
    boy_id = request.form.get("boy_id")
    if boy_id:
        execute("""UPDATE orders SET assigned_to=%s, status='Assigned'
                   WHERE id=%s AND status IN ('Pending','Assigned')""",
                (boy_id, order_id))
        flash(f"Order #{order_id} assigned", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/boy/add", methods=["POST"])
@login_required("admin")
def add_boy():
    f = request.form
    if query("SELECT id FROM users WHERE phone=%s", (f["phone"],), one=True):
        flash("Indha phone number already irukku", "error")
    else:
        execute("INSERT INTO users (name, phone, password, role) VALUES (%s,%s,%s,'delivery')",
                (f["name"], f["phone"], generate_password_hash(f["password"])))
        flash(f"Delivery boy {f['name']} added", "success")
        flash_assigned(auto_assign())  # Pending orders irundha pudhu boy ku pogum
    return redirect(url_for("admin_dashboard"))


# ---------- Admin: Menu management ----------
@app.route("/admin/menu")
@login_required("admin")
def admin_menu():
    items = query(f"SELECT * FROM menu_items {MENU_ORDER}")
    return render_template("admin_menu.html", items=items)


@app.route("/admin/menu/add", methods=["POST"])
@login_required("admin")
def add_menu_item():
    f = request.form
    execute("INSERT INTO menu_items (name, category, price, emoji) VALUES (%s,%s,%s,%s)",
            (f["name"].strip(), f["category"].strip() or "Others", f["price"],
             f.get("emoji", "").strip() or "🍽️"))
    flash(f"{f['name']} menu la add aachu", "success")
    return redirect(url_for("admin_menu"))


@app.route("/admin/menu/<int:item_id>/toggle", methods=["POST"])
@login_required("admin")
def toggle_menu_item(item_id):
    execute("UPDATE menu_items SET available = NOT available WHERE id=%s", (item_id,))
    return redirect(url_for("admin_menu"))


@app.route("/admin/menu/<int:item_id>/delete", methods=["POST"])
@login_required("admin")
def delete_menu_item(item_id):
    execute("DELETE FROM menu_items WHERE id=%s", (item_id,))
    flash("Item delete aachu", "success")
    return redirect(url_for("admin_menu"))


# ---------- Delivery boy ----------
@app.route("/delivery")
@login_required("delivery")
def delivery_dashboard():
    orders = query("""SELECT * FROM orders WHERE assigned_to=%s
                      ORDER BY status='Delivered', id DESC""", (session["user_id"],))
    return render_template("delivery_dashboard.html", orders=orders)


@app.route("/delivery/update/<int:order_id>", methods=["POST"])
@login_required("delivery")
def update_status(order_id):
    order = query("SELECT * FROM orders WHERE id=%s AND assigned_to=%s",
                  (order_id, session["user_id"]), one=True)
    if not order:
        flash("Order not found", "error")
        return redirect(url_for("delivery_dashboard"))

    new_status = request.form.get("status")
    paid = 1 if request.form.get("payment_received") else 0

    # Status munnadi mattum dhaan pogum, pinnadi poga koodadhu
    if new_status in STATUSES and STATUSES.index(new_status) >= STATUSES.index(order["status"]):
        execute("UPDATE orders SET status=%s, payment_received=%s WHERE id=%s",
                (new_status, paid, order_id))
        flash(f"Order #{order_id} -> {new_status}", "success")
        if new_status == "Delivered":
            # Ippo free aagitaan - waiting la irukura order avanuku varum
            for oid, _ in auto_assign():
                flash(f"Pudhu order #{oid} ungaluku assign aagirukku!", "success")
    else:
        flash("Invalid status", "error")
    return redirect(url_for("delivery_dashboard"))


# ---------- Customer: Menu + Order ----------
@app.route("/order")
def order_page():
    items = query(f"SELECT * FROM menu_items WHERE available {MENU_ORDER}")
    menu = {}
    for it in items:
        it["price"] = float(it["price"])
        menu.setdefault(it["category"], []).append(it)
    return render_template("order.html", menu=menu)


@app.route("/api/order", methods=["POST"])
def api_place_order():
    data = request.get_json(silent=True) or {}
    name = str(data.get("customer_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    address = str(data.get("address", "")).strip()
    cart = data.get("items") or []

    if not name or not address:
        return jsonify({"error": "Name and address podunga"}), 400
    if not (phone.isdigit() and len(phone) == 10):
        return jsonify({"error": "10 digit phone number podunga"}), 400

    # Cart: {item_id: qty}
    qty_map = {}
    try:
        for c in cart:
            iid, qty = int(c["id"]), int(c["qty"])
            if 1 <= qty <= 20:
                qty_map[iid] = qty
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid cart"}), 400
    if not qty_map:
        return jsonify({"error": "Cart empty-ah irukku"}), 400

    # Price DB la irundhu dhaan edukurom (browser anupura price-a nambakoodadhu)
    marks = ",".join(["%s"] * len(qty_map))
    rows = query(f"SELECT id, name, price FROM menu_items WHERE available AND id IN ({marks})",
                 tuple(qty_map))
    if len(rows) != len(qty_map):
        return jsonify({"error": "Sila items ippo available illa. Page refresh pannunga"}), 400

    items_text = ", ".join(f"{qty_map[r['id']]} x {r['name']}" for r in rows)
    total = sum(r["price"] * qty_map[r["id"]] for r in rows)

    oid = execute("""INSERT INTO orders (customer_name, address, phone, items, amount)
                     VALUES (%s,%s,%s,%s,%s)""", (name, address, phone, items_text, total))
    auto_assign()
    return jsonify({"order_id": oid, "amount": float(total)})


# ---------- Customer tracking ----------
@app.route("/track")
def track():
    return render_template("track.html")


@app.route("/api/track/<int:order_id>")
def api_track(order_id):
    o = query("""SELECT o.id, o.customer_name, o.status, o.amount, o.updated_at,
                 u.name AS boy_name, u.phone AS boy_phone
                 FROM orders o LEFT JOIN users u ON o.assigned_to=u.id
                 WHERE o.id=%s""", (order_id,), one=True)
    if not o:
        return jsonify({"error": "Order not found"}), 404
    o["amount"] = float(o["amount"])
    o["updated_at"] = o["updated_at"].strftime("%d %b %Y, %I:%M %p")
    o["steps"] = STATUSES
    return jsonify(o)


if __name__ == "__main__":
    app.run(debug=True)
