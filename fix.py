# create_schema.py
import psycopg2
from app import init_db # or wherever your init_db is

# Make sure DATABASE_URL is set correctly in app or env
print("Running init_db...")
init_db()
print("Done.")