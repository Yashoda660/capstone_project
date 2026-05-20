from flask import Flask, render_template, request, redirect, url_for, session, send_file
import sqlite3
import pandas as pd

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Ensure DB schema can store location data on existing databases
def ensure_schema():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            name TEXT,
            time TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    cursor.execute("PRAGMA table_info(attendance)")
    columns = [row[1] for row in cursor.fetchall()]
    if "latitude" not in columns:
        cursor.execute("ALTER TABLE attendance ADD COLUMN latitude REAL")
    if "longitude" not in columns:
        cursor.execute("ALTER TABLE attendance ADD COLUMN longitude REAL")
    conn.commit()
    conn.close()

ensure_schema()

# -------------------------------
# HOME → redirect to scanner ✅
# -------------------------------
@app.route("/")
def home():
    return redirect(url_for("scanner"))

# -------------------------------
# QR SCANNER
# -------------------------------
@app.route("/scanner")
def scanner():
    return render_template("scanner.html")

# -------------------------------
# LOGIN
# -------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return "Invalid credentials!"

    return render_template("login.html")

# -------------------------------
# LOGOUT
# -------------------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

from datetime import datetime

@app.route("/checkin", methods=["POST"])
def checkin():
    data = None
    latitude = None
    longitude = None
    
    if request.is_json:
        payload = request.get_json(force=True)
        data = payload.get("data")
        latitude = payload.get("latitude")
        longitude = payload.get("longitude")
    else:
        data = request.form.get("data")
        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

    if not data:
        return {"success": False, "message": "QR data is missing."}, 400

    try:
        emp_id, name = [part.strip() for part in data.split(",", 1)]
    except Exception:
        return {"success": False, "message": "Invalid QR format. Use emp_id,name."}, 400

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO attendance (emp_id, name, time, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
            (emp_id, name, time_now, latitude, longitude)
        )
    except sqlite3.OperationalError as e:
        return {"success": False, "message": f"Database write error: {str(e)}"}, 500

    conn.commit()
    conn.close()

    return {"success": True, "message": f"{name} checked in successfully."}

# -------------------------------
# DASHBOARD ✅ (FIXED SEARCH)
# -------------------------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    records = []  # Empty initially

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    if request.method == "POST":
        date = request.form.get("date")
        search = request.form.get("name")  # same input field

        if date and search:
            query = """SELECT id, emp_id, name, time, latitude, longitude
                       FROM attendance 
                       WHERE date(time) = date(?) 
                       AND (LOWER(name) LIKE LOWER(?) OR LOWER(emp_id) LIKE LOWER(?))"""
            params = (date, f"%{search}%", f"%{search}%")

        elif date:
            query = """SELECT id, emp_id, name, time, latitude, longitude
                       FROM attendance 
                       WHERE date(time) = date(?)"""
            params = (date,)

        elif search:
            query = """SELECT id, emp_id, name, time, latitude, longitude
                       FROM attendance 
                       WHERE LOWER(name) LIKE LOWER(?) 
                       OR LOWER(emp_id) LIKE LOWER(?)"""
            params = (f"%{search}%", f"%{search}%")
        else:
            query = "SELECT id, emp_id, name, time, latitude, longitude FROM attendance"
            params = ()
    else:
        query = "SELECT id, emp_id, name, time, latitude, longitude FROM attendance ORDER BY time DESC LIMIT 20"
        params = ()

    cursor.execute(query, params)
    records = cursor.fetchall()
    conn.close()

    return render_template("index.html", records=records)
# -------------------------------
# DOWNLOAD CSV
# -------------------------------
@app.route("/download")
def download():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("attendance.db")
    df = pd.read_sql_query("SELECT * FROM attendance", conn)
    conn.close()

    df.to_csv("attendance.csv", index=False)
    return send_file("attendance.csv", as_attachment=True)

# -------------------------------
# NOTIFICATIONS API (REAL-TIME)
# -------------------------------
@app.route("/api/notifications")
def get_notifications():
    if "user" not in session:
        return {"notifications": []}, 403

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    
    # Get latest 10 check-ins with location
    cursor.execute("""
        SELECT id, emp_id, name, time, latitude, longitude 
        FROM attendance 
        ORDER BY time DESC 
        LIMIT 10
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    notifications = []
    for row in rows:
        notifications.append({
            "id": row[0],
            "emp_id": row[1],
            "name": row[2],
            "time": row[3],
            "latitude": row[4],
            "longitude": row[5]
        })
    
    return {"notifications": notifications}

# -------------------------------
# VIEW DB (OPTIONAL)
# -------------------------------
@app.route("/view_db")
def view_db():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attendance")

    rows = cursor.fetchall()
    col_names = [desc[0] for desc in cursor.description]
    conn.close()

    html = "<table border='1'><tr>"
    for col in col_names:
        html += f"<th>{col}</th>"
    html += "</tr>"

    for row in rows:
        html += "<tr>"
        for value in row:
            html += f"<td>{value}</td>"
        html += "</tr>"

    html += "</table>"

    return html

# -------------------------------
# RUN APP ✅
# -------------------------------
if __name__ == "__main__":
    print("✅ App running...")
    app.run(debug=True)