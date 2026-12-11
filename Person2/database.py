import sqlite3


DB_NAME = "insurance.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS insurance (
            vehicle_no TEXT PRIMARY KEY,
            policy_number TEXT NOT NULL,
            insurance_company TEXT NOT NULL,
            start_date TEXT NOT NULL,
            expiry_date TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def insert_sample_data():
    connection = get_connection()
    cursor = connection.cursor()

    sample_data = [
        ("DL01AB1234", "POL1001", "ICICI Lombard", "2025-04-15", "2027-04-14"),
        ("DL02CD5678", "POL1002", "HDFC ERGO", "2024-06-10", "2025-06-09"),
        ("DL03EF9012", "POL1003", "Bajaj Allianz", "2026-08-01", "2027-07-31"),
        ("DL04GH3456", "POL1004", "Tata AIG", "2025-01-20", "2026-01-19")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO insurance
        (vehicle_no, policy_number, insurance_company, start_date, expiry_date)
        VALUES (?, ?, ?, ?, ?)
    """, sample_data)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_table()
    insert_sample_data()
    print("Insurance database created successfully.")
