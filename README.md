# 🚚 QuickDrop – Delivery Management System

**Stack:** HTML + CSS + JS (frontend) · Flask (backend) · MySQL (database)

## Folder structure
```
delivery_system/
├── app.py              # Flask routes (backend logic)
├── setup_db.py         # Password setup (idha mudhalla run pannunga)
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
└── public/static/      # Vercel CDN serve pannum
    ├── style.css
    └── script.js
```

## Run panradhu eppadi
1. MySQL install pannirukanum (XAMPP / MySQL Workbench edhuvum ok).
2. MySQL server odanum (XAMPP-na Control Panel la MySQL Start).
3. Terminal la:
   ```
   pip install -r requirements.txt
   python setup_db.py     # MySQL password kekkum, check panni save pannum, DB ready pannum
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

## 🚀 Vercel la deploy panradhu

Vercel la MySQL odadhu, adhanala cloud database venum. **TiDB Cloud Starter** free, MySQL maadhiriye work aagum.

### 1. TiDB Cloud database
1. https://tidbcloud.com la sign up → **Create Cluster** → **Starter** (free) → region: Mumbai / Singapore
2. Cluster open → **Connect** → **Generate Password** (oru vaati dhaan kaatum, save pannunga)
3. Host, Port (4000), User (`xxxx.root`) note pannunga

### 2. Cloud DB la tables + menu create
Unga PC la:
```
pip install -r requirements.txt
python setup_db.py      ->  2 choose pannunga, TiDB details podunga
```
Kadaisila **7 environment variables** print aagum. Copy pannikonga.

### 3. GitHub
GitHub la pudhu repo create panni indha folder-a upload pannunga.
`local_settings.py` upload panna koodadhu (`.gitignore` adha skip pannum).

### 4. Vercel
1. https://vercel.com → **Add New → Project** → GitHub repo import
2. **Environment Variables** la step 2 la vandha 7 values-um podunga
3. **Deploy** → `https://unga-project.vercel.app` ready!

Code maathi GitHub la push panna Vercel thaana redeploy pannum.
Env variable maathuna: Deployments → ⋯ → **Redeploy**.
