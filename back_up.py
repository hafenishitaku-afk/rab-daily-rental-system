import psycopg2
import csv

import io

import os

from dotenv import load_dotenv

# Load your database credentials
load_dotenv()
DATABASE_URL = os.environ.get("DATABASE_URL")

TABLES = [
    "users", "customers", "bicycles", "branches", 
    "daily_rentals", "rental_payments", "damage_claims", "items"
]

def backup_table(conn, table_name):
    filename = f"backup_{table_name}.csv"
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        if not rows:
            print(f"⚠️ {table_name} is empty. Skipping.")
            return
            
        # Get column names
        colnames = [desc[0] for desc in cursor.description]
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(colnames)
            writer.writerows(rows)
            
        print(f"✅ Saved {len(rows)} rows to {filename}")
    except Exception as e:
        print(f"❌ Error backing up {table_name}: {e}")

def main():
    print("Connecting to database...")
    conn = psycopg2.connect(DATABASE_URL)
    
    for table in TABLES:
        backup_table(conn, table)
        
    conn.close()
    print("🎉 Backup complete! Store these CSV files in your 7-Zip vault.")

if __name__ == "__main__":
    main()
