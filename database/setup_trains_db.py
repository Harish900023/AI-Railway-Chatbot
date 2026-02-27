import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "railway.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# --------------------------------------------------
# Create train_details table WITH base_fare
# --------------------------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS train_details (
    train_no TEXT PRIMARY KEY,
    train_name TEXT,
    source TEXT,
    destination TEXT,
    departure_time TEXT,
    arrival_time TEXT,
    running_days TEXT,
    classes TEXT,
    base_fare INTEGER
)
""")

# --------------------------------------------------
# Insert / Update train data
# --------------------------------------------------
cursor.executemany("""
INSERT OR REPLACE INTO train_details
(train_no, train_name, source, destination, departure_time, arrival_time, running_days, classes, base_fare)
VALUES (?,?,?,?,?,?,?,?,?)
""", [
    ("12727", "Godavari Express", "Hyderabad", "Visakhapatnam", "17:20", "05:30", "Daily", "SL,3A,2A", 600),
    ("12627", "Karnataka Express", "Bangalore", "New Delhi", "19:20", "10:30", "Daily", "SL,3A,2A,1A", 800),
    ("12723", "Telangana Express", "Hyderabad", "New Delhi", "06:25", "10:10", "Daily", "SL,3A,2A", 700),
    ("12951", "Mumbai Rajdhani", "Mumbai", "New Delhi", "16:35", "08:35", "Daily", "3A,2A,1A", 1200)
])

conn.commit()
conn.close()

print("✅ train_details table updated with base_fare successfully.")
