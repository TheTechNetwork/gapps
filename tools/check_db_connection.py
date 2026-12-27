import os

import psycopg
from sqlalchemy.engine.url import make_url

SQLALCHEMY_DATABASE_URI = os.environ.get(
    "SQLALCHEMY_DATABASE_URI", "postgresql://db1:db1@postgres/db1"
)
url = make_url(SQLALCHEMY_DATABASE_URI)

print(
    f"[INFO] Checking if we can connect to the database server: {url.render_as_string()}"
)
try:
    psycopg.connect(
        url.set(drivername="postgresql").render_as_string(hide_password=False),
        connect_timeout=10,
    ).close()
except psycopg.Error as e:
    print(f"[ERROR] {e}".strip())
    print("[ERROR] Unable to connect to the database server")
    exit(1)
print("[INFO] Successfully connected to the database server")
