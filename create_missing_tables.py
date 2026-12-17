import psycopg2, os
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ["DATABASE_URL"])
conn.autocommit = True
cur = conn.cursor()

# 1. login_attempts — needed by get_lockout_status()
cur.execute("""
CREATE TABLE IF NOT EXISTS login_attempts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    username TEXT,
    ip_address TEXT,
    success BOOLEAN DEFAULT FALSE,
    attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print("✅ login_attempts created")

# 2. warnings — needed by ensure_schema_columns
cur.execute("""
CREATE TABLE IF NOT EXISTS warnings (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER,
    level TEXT,
    message TEXT,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print("✅ warnings created")

# 3. pending_registrations — needed by ensure_schema_columns
cur.execute("""
CREATE TABLE IF NOT EXISTS pending_registrations (
    id SERIAL PRIMARY KEY,
    full_name TEXT,
    phone TEXT,
    email TEXT,
    password_hash TEXT,
    role TEXT,
    status TEXT DEFAULT 'Pending',
    rejection_reason TEXT,
    reviewed_by INTEGER,
    reviewed_at TIMESTAMP,
    generated_username TEXT,
    generated_password TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print("✅ pending_registrations created")

# 4. suggestions — needed by ensure_schema_columns
cur.execute("""
CREATE TABLE IF NOT EXISTS suggestions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    user_name TEXT NOT NULL,
    user_role TEXT NOT NULL,
    content_type TEXT NOT NULL,
    content TEXT,
    file_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print("✅ suggestions created")

conn.close()
print("\n🎉 Missing tables created!")