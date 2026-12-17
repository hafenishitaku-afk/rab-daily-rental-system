import psycopg2, os
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ["DATABASE_URL"])
cur = conn.cursor()

for t in ["users", "customers", "bicycles", "branches", "daily_rentals", "rental_payments", "damage_claims", "items"]:
    try:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        count = cur.fetchone()[0]
        print(f"{t}: {count} rows")
    except Exception as e:
        conn.rollback()
        print(f"{t}: ERROR ({e})")

conn.close()