import psycopg2, csv, os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]

# Order matters: children first, then parents (for TRUNCATE)
TRUNCATE_ORDER = [
    "rental_payments",
    "daily_rentals",
    "bicycles",
    "branches",
    "customers",
    "users",
]

# Import order: parents first, then children
INSERT_ORDER = [
    "users",
    "customers",
    "branches",
    "bicycles",
    "daily_rentals",
    "rental_payments",
]

conn = psycopg2.connect(DATABASE_URL)
conn.autocommit = False
cur = conn.cursor()

# 1. Truncate in child→parent order with CASCADE
print("Clearing existing data...")
for t in TRUNCATE_ORDER:
    try:
        cur.execute(f"TRUNCATE TABLE {t} RESTART IDENTITY CASCADE;")
        conn.commit()
        print(f"  cleared {t}")
    except Exception as e:
        conn.rollback()
        print(f"  ⚠️ could not clear {t}: {e}")

# 2. Import CSVs in parent→child order
for t in INSERT_ORDER:
    path = f"backup_{t}.csv"
    if not os.path.exists(path):
        print(f"⚠️ {path} missing — skipping")
        continue

    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        cols = ",".join(headers)
        placeholders = ",".join(["%s"] * len(headers))
        sql = f"INSERT INTO {t} ({cols}) VALUES ({placeholders})"

        count = 0
        try:
            for row in reader:
                # Convert empty strings to None for numeric/date columns
                cleaned = [None if v == "" else v for v in row]
                cur.execute(sql, cleaned)
                count += 1
            conn.commit()
            print(f"✅ {t}: restored {count} rows")
        except Exception as e:
            conn.rollback()
            print(f"❌ {t}: failed → {e}")

# 3. Reset sequences
print("\nResetting sequences...")
for t in INSERT_ORDER:
    try:
        cur.execute(f"""
            SELECT setval(pg_get_serial_sequence('{t}', 'id'),
                          COALESCE((SELECT MAX(id) FROM {t}), 1), true)
        """)
        conn.commit()
        print(f"✅ {t}: sequence reset")
    except Exception as e:
        conn.rollback()
        print(f"⚠️ {t}: sequence reset failed → {e}")

conn.close()
print("\n🎉 Restore complete.")