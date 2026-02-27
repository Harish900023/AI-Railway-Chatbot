import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "railway.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS pnr_details (
    pnr TEXT PRIMARY KEY,
    train_no TEXT,
    train_name TEXT,
    source TEXT,
    destination TEXT,
    journey_date TEXT,
    departure_time TEXT,
    arrival_time TEXT,
    platform_no TEXT,
    coach TEXT,
    seat_no TEXT,
    status TEXT
)
""")

cursor.execute("""
INSERT OR REPLACE INTO pnr_details VALUES
('1234567890', '12727', 'Godavari Express', 'Hyderabad', 'Visakhapatnam',
 '2026-02-15', '17:20', '05:30', '3', 'S4', '45', 'Confirmed')
""")

conn.commit()
conn.close()

print("✅ Database created and PNR table added successfully.")
