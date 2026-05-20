import sqlite3

# Connect to your attendance database
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Fetch all rows
cursor.execute("SELECT * FROM attendance")
rows = cursor.fetchall()

# Print each row
for row in rows:
    print(row)

conn.close()
