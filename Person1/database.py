import sqlite3

DB_NAME = "registration.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            registration_number TEXT PRIMARY KEY,
            vehicle_type TEXT NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            color TEXT,
            registration_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    print("Registration database created successfully.")


def insert_sample_data():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    vehicles = [
        ("DL01AB1234", "Car", "Hyundai", "Creta", "White", "2021-04-15"),
        ("CG07CD5678", "Bike", "Honda", "Activa", "Black", "2020-09-21"),
        ("MH12XY9876", "Car", "Tata", "Nexon", "Blue", "2023-01-10"),
        ("KA01MN4321", "Car", "Maruti Suzuki", "Swift", "Red", "2019-06-18"),
        ("RJ14PQ2468", "Bike", "Royal Enfield", "Classic 350", "Black", "2022-11-05")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO vehicles
        (registration_number, vehicle_type, make, model, color, registration_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, vehicles)

    conn.commit()
    conn.close()

    print("Sample registration data inserted successfully.")


if __name__ == "__main__":
    create_database()
    insert_sample_data()
