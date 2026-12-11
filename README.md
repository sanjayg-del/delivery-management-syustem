# QuickDrop – Delivery Management System

**Stack:** HTML/CSS/JavaScript · Flask · Supabase PostgreSQL

## Supabase setup
1. Create a Supabase project and copy its PostgreSQL connection URI from Project Settings → Database. Use the session pooler URI if direct connectivity is unavailable from your host.
2. Copy `.env.example` to `.env`; set `DATABASE_URL` and a strong random `SECRET_KEY`. URL-encode reserved password characters (for example, `#` as `%23`). Never commit `.env`.
3. Run the complete `schema.sql` script in Supabase SQL Editor.
4. Install and initialize:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python init_db.py
   python app.py
   ```
5. Open http://127.0.0.1:5000.

Initial admin phone: `9999999999`. Set `INITIAL_ADMIN_PASSWORD` before initialization; otherwise development fallback is `admin123`. Change it before public deployment.

## Vercel
Set `DATABASE_URL` and `SECRET_KEY` in Vercel Project → Settings → Environment Variables, then redeploy. Use a Supabase connection method reachable from Vercel (session pooler is often suitable for serverless). Never expose database credentials or Supabase secret/service-role keys in frontend code.

## Notes
- Database access uses Psycopg 3 and PostgreSQL SQL.
- Run `schema.sql` in Supabase SQL Editor; PostgreSQL does not support MySQL's `CREATE DATABASE`, `USE`, `ENUM`, `AUTO_INCREMENT`, or `ON UPDATE CURRENT_TIMESTAMP` syntax.
- The app uses PostgreSQL advisory locks for automatic order assignment.
- Existing MySQL rows are not copied automatically; migrate users, orders and menu data separately if you need to preserve them.
