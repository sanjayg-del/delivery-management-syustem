"""Database setup - idha run pannunga: python setup_db.py

1) Local  - unga computer MySQL. Password local_settings.py la save aagum.
2) Cloud  - TiDB Cloud (Vercel ku). Tables + admin + menu create pannum,
            apram Vercel la podavendiya values-a print pannum."""
import os
import subprocess
import sys
from getpass import getpass

import pymysql

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL_SETTINGS = os.path.join(HERE, "local_settings.py")


def ask(prompt, default=""):
    value = input(f"{prompt} [{default}]: " if default else f"{prompt}: ").strip()
    return value or default


def try_connect(s):
    args = dict(host=s["DB_HOST"], port=int(s["DB_PORT"]), user=s["DB_USER"],
                password=s["DB_PASSWORD"], charset="utf8mb4")
    if s["DB_SSL"] == "true":
        import certifi
        args.update(ssl_ca=certifi.where(), ssl_verify_cert=True, ssl_verify_identity=True)
    pymysql.connect(**args).close()


print("=" * 55)
print(" QuickDrop - Database setup")
print("=" * 55)
print("1) Local MySQL (unga computer)")
print("2) Cloud - TiDB (Vercel deploy ku)")
mode = ask("Choose 1 or 2", "1")
cloud = mode == "2"

while True:
    if cloud:
        print("\nTiDB console -> Connect button la irukura values podunga:")
        s = {
            "DB_HOST": ask("Host (gateway01....tidbcloud.com)"),
            "DB_PORT": ask("Port", "4000"),
            "DB_USER": ask("User (xxxxxxx.root)"),
            "DB_SSL": "true",
        }
    else:
        s = {"DB_HOST": "localhost", "DB_PORT": "3306",
             "DB_USER": ask("MySQL username", "root"), "DB_SSL": "false"}
    print("(Password type pannumbodhu screen la theriyadhu - adhu normal)")
    s["DB_PASSWORD"] = getpass("Password: ")

    try:
        try_connect(s)
        print("\n✅ Connected!\n")
        break
    except pymysql.err.OperationalError as e:
        code = e.args[0]
        if code == 1045:
            print("\n❌ User / password thappu (Access denied).")
            if cloud:
                print("   - User name la prefix irukanum: 2abc123XYZ.root maadhiri")
                print("   - Password marandhuteenga na TiDB la 'Reset Password' pannunga")
            else:
                print("   - MySQL 8.0 Command Line Client la idhe password vechu login aagudha nu paarunga")
        elif code == 2003:
            if cloud:
                print("\n❌ TiDB host reach aagala. Host / port / internet check pannunga.")
            else:
                print("\n❌ MySQL server odala.")
                print("   - XAMPP-na: Control Panel la MySQL 'Start'")
                print("   - Illana: Win+R -> services.msc -> MySQL80 -> Start")
        else:
            print(f"\n❌ Error: {e}")
    except RuntimeError as e:
        if "cryptography" in str(e):
            print("\n❌ Package missing. Run pannunga:  pip install -r requirements.txt")
            sys.exit(1)
        raise
    except Exception as e:  # SSL errors etc.
        print(f"\n❌ Error: {e}")
    if ask("Thirumba try pannava? (y/n)", "y").lower() != "y":
        sys.exit(1)

s["DB_NAME"] = "delivery_db"

if not cloud:
    with open(LOCAL_SETTINGS, "w", encoding="utf-8") as f:
        f.write("# setup_db.py create pannadhu - GitHub ku upload pannadheenga\n")
        for k, v in s.items():
            f.write(f"{k} = {v!r}\n")
    print("💾 Saved to local_settings.py\n")

# Tables + admin + 100 menu items (env vars vechu init_db ku anuppurom)
env = dict(os.environ, **s)
subprocess.run([sys.executable, "init_db.py"], cwd=HERE, env=env, check=True)

if cloud:
    import secrets
    print("\n" + "=" * 55)
    print(" Vercel -> Project -> Settings -> Environment Variables")
    print(" la indha 7 values-um add pannunga:")
    print("=" * 55)
    for k in ["DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME", "DB_SSL"]:
        shown = "(neenga type panna password)" if k == "DB_PASSWORD" else s[k]
        print(f"  {k:<12} = {shown}")
    print(f"  {'SECRET_KEY':<12} = {secrets.token_hex(24)}")
    print("\nApram Vercel la Redeploy pannunga.")
else:
    print("\n🎉 Ready! Ippo run pannunga:  python app.py")
    print("   Flask already odikittu irundha, Ctrl+C potu thirumba start pannunga.")
