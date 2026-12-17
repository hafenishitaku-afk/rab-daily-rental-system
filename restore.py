import os
import psycopg2
from dotenv import load_dotenv

# Load your database credentials
load_dotenv()
DATABASE_URL = os.environ.get("DATABASE_URL")

TABLES = [
    "users", "customers", "bicycles", "branches", 
    "daily_rentals", "rental_payments", "damage_claims", "items"
]

def fix_sequences():
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    for table in TABLES:
        try:
            # This finds the highest ID and sets the next auto-increment to be +1
            sql = f"""
                SELECT setval(
                    pg_get_serial_sequence('{table}', 'id'),
                    COALESCE((SELECT MAX(id) FROM {table}), 1)
                );
            """
            cursor.execute(sql)
            print(f"✅ Fixed sequence for {table}")
        except Exception as e:
            print(f"❌ Could not fix {table}: {e}")
            conn.rollback()
            
    conn.commit()
    cursor.close()
    conn.close()
    print("🎉 All sequences fixed!")

if __name__ == "__main__":
    fix_sequences()



