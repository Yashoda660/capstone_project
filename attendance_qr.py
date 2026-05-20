import cv2
from pyzbar.pyzbar import decode
import sqlite3
from datetime import datetime
import time

# To avoid duplicate scans
scanned_data = set()

# Start webcam
cap = cv2.VideoCapture(0)

print("📷 Scanning QR... Press 'q' to quit")

while True:
    success, frame = cap.read()

    if not success:
        break

    for obj in decode(frame):
        decoded_text = obj.data.decode("utf-8")

        # ✅ Avoid duplicate continuous scan
        if decoded_text in scanned_data:
            continue

        scanned_data.add(decoded_text)

        print("QR Data:", decoded_text)

        # ✅ SAFE SPLIT
        data = decoded_text.strip()

        if "," in data:
            emp_id, emp_name = data.split(",", 1)
        else:
            emp_id = data
            emp_name = "Unknown"

        print("Employee ID:", emp_id)
        print("Name:", emp_name)

        # ✅ Current Time
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print("Time:", timestamp)

        # ✅ Save to DB
        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO attendance (emp_id, name, time) VALUES (?, ?, ?)",
            (emp_id, emp_name, timestamp)
        )

        conn.commit()
        conn.close()

        print("✅ Attendance marked!\n")

        # ✅ Delay to prevent spam inserts
        time.sleep(2)

    # Show camera
    cv2.imshow("QR Scanner", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()