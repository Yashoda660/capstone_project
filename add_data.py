import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("INSERT INTO attendance (name, time) VALUES (?, datetime('now'))", ("Yashoda",))
cursor.execute("INSERT INTO attendance (name, time) VALUES (?, datetime('now'))", ("Rahul",))
cursor.execute("INSERT INTO attendance (name, time) VALUES (?, datetime('now'))", ("Anjali",))

conn.commit()
conn.close()

print("✅ Sample data inserted")