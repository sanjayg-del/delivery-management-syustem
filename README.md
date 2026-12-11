# 🚚 QuickDrop – Delivery Management System

**Stack:** HTML + CSS + JS (frontend) · Flask (backend) · MySQL (database)

## Folder structure
```
delivery_system/
├── app.py              # Flask routes (backend logic)
├── config.py           # MySQL password inga podunga
├── init_db.py          # Tables + default admin + 100 menu items
├── menu_data.py        # 100 items list (Breakfast / Lunch / Dinner)
├── seed_menu.py        # Menu-a 100 items vechu reset pannum
├── schema.sql          # Database tables
├── requirements.txt
├── templates/          # HTML pages (Jinja)
│   ├── base.html
│   ├── login.html
│   ├── admin_dashboard.html
│   ├── add_order.html
│   ├── admin_menu.html
│   ├── order.html
│   ├── delivery_dashboard.html
│   └── track.html
└── static/
    ├── style.css
    └── script.js
```

## Run panradhu eppadi
1. MySQL install pannirukanum (XAMPP / MySQL Workbench edhuvum ok).
2. `config.py` la unga MySQL password podunga.
3. Terminal la:
   ```
   pip install -r requirements.txt
   python init_db.py      # pazhaya DB irundhalum safe-ah menu table add pannum
   python app.py
   ```
4. Browser la open: http://127.0.0.1:5000

Already pazhaya menu irundha (10 items), 100 items ku maatha: `python seed_menu.py`

**Default admin login:** phone `9999999999` · password `admin123`

## Flow (demo ku)
1. Admin login → "Add Delivery Boy" la 2 boys add pannunga
2. Logout → home page la **Menu** varum → items ADD panni, name/phone/address potu **Place Order**
3. Free-ah irukura delivery boy ku order **automatic-ah assign** aagum → track page ku pogum
4. Delivery boy login → status update → "Delivered" pottadhum, waiting la irukura adutha order avanuku thaana varum
5. Admin → **Manage Menu** la items add / delete / out of stock pannalam

## Auto-assign rules
- Free boy = kaila Delivered aagadha order edhuvum illadhavan
- Rendu peru free-na, romba neram free-ah irukuravan ku first
- Yaarum free illana order **Pending** la wait pannum. Yaaraavadhu deliver panni mudichaalo, pudhu boy add pannaalo, thaana assign aagum
- Admin dashboard la manual-ah re-assign-um pannalam

## Pages
| URL | Yaaruku | Enna |
|---|---|---|
| `/` , `/order` | Customer | Menu + cart + order |
| `/login` | Admin, Delivery boy | Login |
| `/admin` | Admin | Stats, orders, assign, boys list |
| `/admin/order/add` | Admin | Phone order manual-ah add |
| `/admin/menu` | Admin | Menu manage |
| `/delivery` | Delivery boy | My orders + status update |
| `/track` | Customer | Order tracking timeline |
| `/api/track/<id>` | JS | Tracking JSON |
| `/api/order` | JS | Order place (POST JSON) |
