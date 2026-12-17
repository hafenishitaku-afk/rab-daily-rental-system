# fix_login_attempts.py
import psycopg2, os
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ["DATABASE_URL"])
conn.autocommit = True
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS login_attempts;")
cur.execute("""
CREATE TABLE login_attempts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE,
    failed_count INTEGER DEFAULT 0,
    locked_until TIMESTAMP,
    last_attempt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print("✅ login_attempts recreated with failed_count + locked_until")
conn.close()