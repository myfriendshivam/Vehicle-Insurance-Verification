import sqlite3

DB_NAME = "registration.db"

conn = sqlite3.connect(DB_NAME)

# Allows us to access columns using their names
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

registration_number = "DL01AB1234"

cursor.execute(
    "SELECT * FROM vehicles WHERE registration_number = ?",
    (registration_number,)
)

vehicle = cursor.fetchone()

if vehicle:
    print("Vehicle found!")
    print("Registration Number:", vehicle["registration_number"])
    print("Vehicle Type:", vehicle["vehicle_type"])
    print("Make:", vehicle["make"])
    print("Model:", vehicle["model"])
    print("Color:", vehicle["color"])
    print("Registration Date:", vehicle["registration_date"])
else:
    print("Vehicle not found.")

conn.close()
