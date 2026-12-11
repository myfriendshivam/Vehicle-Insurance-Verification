import sqlite3
from datetime import datetime


DATABASE = "reports.db"


# =========================================================
# CREATE DATABASE
# =========================================================

def create_database():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_no TEXT NOT NULL,
            reason TEXT NOT NULL,
            report_time TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# =========================================================
# CREATE REPORT
# =========================================================

def create_report(vehicle_no, reason):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    report_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO reports (
            vehicle_no,
            reason,
            report_time,
            status
        )
        VALUES (?, ?, ?, ?)
    """, (
        vehicle_no,
        reason,
        report_time,
        "REPORTED"
    ))

    connection.commit()

    report_id = cursor.lastrowid

    connection.close()

    return report_id


# =========================================================
# GET ALL REPORTS
# =========================================================

def get_reports():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM reports
        ORDER BY id DESC
    """)

    reports = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return reports
