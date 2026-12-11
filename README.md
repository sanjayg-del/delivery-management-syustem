# 🚚 QuickDrop – Delivery Management System

**Stack:** HTML + CSS + JS (frontend) · Flask (backend) · PostgreSQL – Supabase (database) · Vercel (hosting)

## Folder structure
```
delivery_system/
├── app.py              # Flask routes (backend logic)
├── setup_db.py         # Supabase setup (idha mudhalla run pannunga)
├── config.py           # Settings (.env / Vercel env vars la irundhu)
├── .env.example        # .env eppadi irukanum nu sample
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
└── public/static/      # Vercel CDN serve pannum
    ├── style.css
    └── script.js
```

## Run panradhu eppadi (local)
1. Supabase project venum (keela **Supabase setup** paarunga).
2. Terminal la:
   ```
   pip install -r requirements.txt
   python setup_db.py     # Supabase URL + password kekkum, check panni .env la save pannum, tables create pannum
   python app.py
   ```
3. Browser la open: http://127.0.0.1:5000

Menu-a 100 items ku reset panna: `python seed_menu.py`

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

## 🚀 Supabase + Vercel deploy

### 1. Supabase project
1. https://supabase.com → **New project** → region: **Mumbai (ap-south-1)** → database password set pannunga (save pannikonga)
2. Project open → mela **Connect** button → **Transaction pooler** section la URI copy pannunga:
   `postgresql://postgres.xxxx:[YOUR-PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres`

⚠️ **Direct connection** (`db.xxxx.supabase.co`) URL use panna koodadhu - adhu IPv6 mattum, Vercel la connect aagadhu.

### 2. Tables + menu create (unga PC la)
```
pip install -r requirements.txt
python setup_db.py
```
URL paste panni password kudunga. Kadaisila **DATABASE_URL** and **SECRET_KEY** print aagum.

### 3. Vercel
1. Vercel → Project → **Settings → Environment Variables** → `DATABASE_URL`, `SECRET_KEY` add pannunga
2. **Deployments → ⋯ → Redeploy**

GitHub la push panna Vercel thaana redeploy pannum.

⚠️ `.env` file-a GitHub la upload panna koodadhu - adhula password irukku (`.gitignore` adha skip pannum).
