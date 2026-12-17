import psycopg2, csv, os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]

# Order to truncate (children first)
TRUNCATE_ORDER = [
    "rental_payments",
    "daily_rentals",
    "bicycles",
    "branches",
    "customers",
    "users",
]

# Order to insert (parents first)
INSERT_ORDER = [
    "users",
    "customers",
    "branches",
    "bicycles",
    "daily_rentals",
    "rental_payments",
]

# Extra columns from ensure_schema_columns (types for Postgres)
EXTRA_COLUMNS = {
    "users": {
        "twofa_required": "BOOLEAN DEFAULT FALSE",
        "last_active": "TIMESTAMP",
        "totp_secret": "TEXT",
        "totp_enabled": "BOOLEAN DEFAULT FALSE",
    },
    "customers": {
        "gender": "TEXT",
        "banned_until": "TEXT",
    },
    "branches": {
        "status": "TEXT DEFAULT 'Open'",
        "status_message": "TEXT",
    },
    "bicycles": {
        "current_station_id": "INTEGER",
        "condition_notes": "TEXT",
    },
    "daily_rentals": {
        "started_by_user_id": "INTEGER",
        "ended_by_user_id": "INTEGER",
        "cancelled_by_user_id": "INTEGER",
        "start_station_id": "INTEGER",
        "end_station_id": "INTEGER",
        "expected_end_station_id": "INTEGER",
        "start_condition_note": "TEXT",
    },
}

conn = psycopg2.connect(DATABASE_URL)
conn.autocommit = False
cur = conn.cursor()

# -----------------------------------------------------
# 1. Truncate in child → parent order
# -----------------------------------------------------
print("Clearing existing data...")
for t in TRUNCATE_ORDER:
    try:
        cur.execute(f"TRUNCATE TABLE {t} RESTART IDENTITY CASCADE;")
        conn.commit()
        print(f"  cleared {t}")
    except Exception as e:
        conn.rollback()
        print(f"  ⚠️ could not clear {t}: {e}")

# -----------------------------------------------------
# 2. Add missing columns (from CSV headers) before insert
# -----------------------------------------------------
print("\nAdding missing columns from CSV headers...")

for t in INSERT_ORDER:
    path = f"backup_{t}.csv"
    if not os.path.exists(path):
        continue

    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)

    # Get existing columns
    cur.execute("""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = %s
    """, (t,))
    existing = {row[0] for row in cur.fetchall()}

    for col in headers:
        if col not in existing:
            # Use the EXTRA_COLUMNS mapping if known, otherwise default TEXT
            col_def = EXTRA_COLUMNS.get(t, {}).get(col, "TEXT")
            try:
                cur.execute(f"ALTER TABLE {t} ADD COLUMN {col} {col_def};")
                conn.commit()
                print(f"  ✅ added {t}.{col} ({col_def})")
            except Exception as e:
                conn.rollback()
                print(f"  ⚠️ could not add {t}.{col}: {e}")

# -----------------------------------------------------
# 3. Restore CSVs in parent → child order
# -----------------------------------------------------
print("\nRestoring CSV data...")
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
                # Convert empty strings to None
                cleaned = [None if v == "" else v for v in row]
                cur.execute(sql, cleaned)
                count += 1
            conn.commit()
            print(f"✅ {t}: restored {count} rows")
        except Exception as e:
            conn.rollback()
            print(f"❌ {t}: failed → {e}")

# -----------------------------------------------------
# 4. Reset primary key sequences
# -----------------------------------------------------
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