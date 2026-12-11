from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)

DB_NAME = "insurance.db"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "Person 2 Insurance Service"
    })


# =========================================================
# GET ALL INSURANCE RECORDS
# =========================================================

@app.route("/insurance", methods=["GET"])
def get_all_insurance():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM insurance")
    rows = cursor.fetchall()

    connection.close()

    records = [dict(row) for row in rows]

    return jsonify(records)


# =========================================================
# GET INSURANCE RECORD OF ONE VEHICLE
# =========================================================

@app.route("/insurance/<vehicle_no>", methods=["GET"])
def get_insurance(vehicle_no):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM insurance WHERE vehicle_no = ?",
        (vehicle_no,)
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return jsonify({
            "error": "Insurance record not found"
        }), 404

    return jsonify(dict(row))


# =========================================================
# ADD A NEW INSURANCE RECORD
# =========================================================

@app.route("/insurance", methods=["POST"])
def add_insurance():

    data = request.get_json()

    required_fields = [
        "vehicle_no",
        "policy_number",
        "insurance_company",
        "start_date",
        "expiry_date"
    ]

    if not data or not all(field in data for field in required_fields):
        return jsonify({
            "error": "Missing required fields"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO insurance
            (
                vehicle_no,
                policy_number,
                insurance_company,
                start_date,
                expiry_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["vehicle_no"],
            data["policy_number"],
            data["insurance_company"],
            data["start_date"],
            data["expiry_date"]
        ))

        connection.commit()

    except sqlite3.IntegrityError:
        connection.close()

        return jsonify({
            "error": "Insurance record already exists for this vehicle"
        }), 409

    connection.close()

    return jsonify({
        "message": "Insurance record added successfully"
    }), 201


# =========================================================
# UPDATE AN EXISTING INSURANCE RECORD
# =========================================================

@app.route("/insurance/<vehicle_no>", methods=["PUT"])
def update_insurance(vehicle_no):

    data = request.get_json()

    required_fields = [
        "policy_number",
        "insurance_company",
        "start_date",
        "expiry_date"
    ]

    if not data or not all(field in data for field in required_fields):
        return jsonify({
            "error": "Missing required fields"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE insurance
        SET policy_number = ?,
            insurance_company = ?,
            start_date = ?,
            expiry_date = ?
        WHERE vehicle_no = ?
    """, (
        data["policy_number"],
        data["insurance_company"],
        data["start_date"],
        data["expiry_date"],
        vehicle_no
    ))

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()

        return jsonify({
            "error": "Insurance record not found"
        }), 404

    connection.close()

    return jsonify({
        "message": "Insurance record updated successfully"
    })


# =========================================================
# DELETE AN INSURANCE RECORD
# =========================================================

@app.route("/insurance/<vehicle_no>", methods=["DELETE"])
def delete_insurance(vehicle_no):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM insurance WHERE vehicle_no = ?",
        (vehicle_no,)
    )

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()

        return jsonify({
            "error": "Insurance record not found"
        }), 404

    connection.close()

    return jsonify({
        "message": "Insurance record deleted successfully"
    })


# =========================================================
# START SERVER
# =========================================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5002,
        debug=True
    )
