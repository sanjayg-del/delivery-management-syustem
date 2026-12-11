"""Supabase database setup - idha run pannunga: python setup_db.py

1. Supabase URL + password kekkum, connect aagudha nu check pannum
2. .env file la save pannum (unga computer ku - GitHub ku pogaadhu)
3. Tables + admin + 100 menu items create pannum
4. Vercel la podavendiya values-a print pannum"""
import os
import secrets
import subprocess
import sys
from getpass import getpass
from urllib.parse import quote, urlsplit

import config

ENV_FILE = os.path.join(config.HERE, ".env")

print("=" * 60)
print(" QuickDrop - Supabase database setup")
print("=" * 60)
print("""
Supabase la URL eduka:
  Project open -> mela 'Connect' button -> 'Transaction pooler' section
  -> URI copy pannunga. Indha maadhiri irukum:
  postgresql://postgres.abcdxyz:[YOUR-PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres
""")

while True:
    url = input("URL paste pannunga: ").strip().strip('"').strip("'")
    if not url.startswith(("postgres://", "postgresql://")):
        print("❌ Idhu postgresql:// la start aaganum. Supabase la irundhu full URI copy pannunga.\n")
        continue

    try:
        # [YOUR-PASSWORD] brackets-a urlsplit IPv6 nu nenaikum - check ku dummy podrom
        host = urlsplit(url.replace("[YOUR-PASSWORD]", "x")).hostname or ""
    except ValueError:
        print("❌ URL format thappu. Supabase la irundhu thirumba copy pannunga.\n")
        continue
    if host.startswith("db.") and host.endswith(".supabase.co"):
        print("\n⚠️  Idhu 'Direct connection' URL. Vercel la idhu work aagadhu (IPv6 mattum).")
        print("   Connect -> 'Transaction pooler' URL (port 6543, pooler.supabase.com) copy pannunga.\n")
        continue

    if "[YOUR-PASSWORD]" in url:
        print("(Password type pannumbodhu screen la theriyadhu - adhu normal)")
        pw = getpass("Supabase database password: ")
        # @ # / maadhiri special characters irundha URL la encode pannanum
        url = url.replace("[YOUR-PASSWORD]", quote(pw, safe=""))

    try:
        config.connect(url).close()
        print("\n✅ Connected!\n")
        break
    except Exception as e:  # noqa: BLE001 - user ku simple message
        text = str(e).lower()
        if "password authentication failed" in text:
            print("\n❌ Password thappu. Marandhuteenga na Supabase -> Project Settings -> Database ->")
            print("   'Reset database password' pannunga.\n")
        elif "tenant or user not found" in text:
            print("\n❌ User name thappu. URL la user 'postgres.xxxxxx' maadhiri irukanum.\n")
        elif "psycopg" in text and "import" in text:
            print("\n❌ Package missing. Run pannunga:  pip install -r requirements.txt")
            sys.exit(1)
        else:
            print(f"\n❌ Connect aagala: {e}\n")
        if input("Thirumba try pannava? (y/n) [y]: ").strip().lower() == "n":
            sys.exit(1)

secret_key = secrets.token_hex(24)
admin_pw = config.INITIAL_ADMIN_PASSWORD
with open(ENV_FILE, "w", encoding="utf-8") as f:
    f.write("# setup_db.py create pannadhu - indha file-a GitHub ku upload pannadheenga\n")
    f.write(f"DATABASE_URL={url}\n")
    f.write(f"SECRET_KEY={secret_key}\n")
    f.write(f"INITIAL_ADMIN_PASSWORD={admin_pw}\n")
print("💾 Saved to .env\n")

env = dict(os.environ, DATABASE_URL=url)
subprocess.run([sys.executable, "init_db.py"], cwd=config.HERE, env=env, check=True)

print("\n" + "=" * 60)
print(" Vercel -> Project -> Settings -> Environment Variables")
print(" la indha 2 values-um add pannunga:")
print("=" * 60)
print(f"\n  Key:   DATABASE_URL\n  Value: {url}\n")
print(f"  Key:   SECRET_KEY\n  Value: {secret_key}\n")
print("Apram Vercel -> Deployments -> ⋯ -> Redeploy.")
print("Local la run panna:  python app.py")
