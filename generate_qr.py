import qrcode

# Example employee data
employees = [
    ("EMP001", "John"),
    ("EMP002", "Mary"),
    ("EMP003", "Alex")
]

for emp_id, emp_name in employees:
    data = f"{emp_id},{emp_name}"   # Encode both ID and Name
    img = qrcode.make(data)
    img.save(f"{emp_id}.png")
    print(f"QR code generated for {emp_id} - {emp_name}")
