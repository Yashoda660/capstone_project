import sqlite3

# Connect to your attendance.db
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Show the structure of the attendance table
cursor.execute("PRAGMA table_info(attendance)")
print(cursor.fetchall())

conn.close()
