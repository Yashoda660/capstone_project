import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Create attendance table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id TEXT,
    name TEXT,
    time TEXT,
    latitude REAL,
    longitude REAL
)
""")

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Insert admin safely (no crash if already exists)
try:
    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        ("admin", "admin123")
    )
except:
    pass

conn.commit()
conn.close()

print("✅ Database created successfully")