from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)

DB_NAME = "registration.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    return jsonify({
        "service": "Person 1 - Vehicle Registration Service",
        "status": "Running"
    })


# ---------------------------------------------------
# GET ALL VEHICLES
# ---------------------------------------------------
@app.route("/vehicles", methods=["GET"])
def get_all_vehicles():

    conn = get_db_connection()

    vehicles = conn.execute(
        "SELECT * FROM vehicles"
    ).fetchall()

    conn.close()

    return jsonify([dict(v) for v in vehicles])


# ---------------------------------------------------
# GET SINGLE VEHICLE
# ---------------------------------------------------
@app.route("/vehicles/<registration_number>", methods=["GET"])
def get_vehicle(registration_number):

    conn = get_db_connection()

    vehicle = conn.execute(
        "SELECT * FROM vehicles WHERE registration_number=?",
        (registration_number,)
    ).fetchone()

    conn.close()

    if vehicle is None:
        return jsonify({"error": "Vehicle not found"}), 404

    return jsonify(dict(vehicle))


# ---------------------------------------------------
# ADD VEHICLE
# ---------------------------------------------------
@app.route("/vehicles", methods=["POST"])
def add_vehicle():

    data = request.get_json()

    conn = get_db_connection()

    try:
        conn.execute("""
            INSERT INTO vehicles
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["registration_number"],
            data["vehicle_type"],
            data["make"],
            data["model"],
            data["color"],
            data["registration_date"]
        ))

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Vehicle already exists"}), 400

    conn.close()

    return jsonify({"message": "Vehicle added successfully"}), 201


# ---------------------------------------------------
# UPDATE VEHICLE
# ---------------------------------------------------
@app.route("/vehicles/<registration_number>", methods=["PUT"])
def update_vehicle(registration_number):

    data = request.get_json()

    conn = get_db_connection()

    cursor = conn.execute("""
        UPDATE vehicles
        SET vehicle_type=?,
            make=?,
            model=?,
            color=?,
            registration_date=?
        WHERE registration_number=?
    """, (
        data["vehicle_type"],
        data["make"],
        data["model"],
        data["color"],
        data["registration_date"],
        registration_number
    ))

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Vehicle not found"}), 404

    conn.close()

    return jsonify({"message": "Vehicle updated successfully"})


# ---------------------------------------------------
# DELETE VEHICLE
# ---------------------------------------------------
@app.route("/vehicles/<registration_number>", methods=["DELETE"])
def delete_vehicle(registration_number):

    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM vehicles WHERE registration_number=?",
        (registration_number,)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Vehicle not found"}), 404

    conn.close()

    return jsonify({"message": "Vehicle deleted successfully"})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": "person1-registration",
        "status": "ok"
    })



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
