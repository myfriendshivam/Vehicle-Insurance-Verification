from flask import Flask, jsonify

from Person3.integrated import (
    get_integrated_data,
    clean_vehicle_number
)


app = Flask(__name__)


# =========================================================
# HOME
# =========================================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "service": "Person 3 Data Integration Service",
        "status": "running",
        "description": (
            "Integrates vehicle registration data from "
            "Person 1 with insurance data from Person 2."
        )
    })


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "ok",
        "service": "Person 3 Integration API"
    })


# =========================================================
# GET ALL INTEGRATED VEHICLES
# =========================================================

@app.route("/integrated", methods=["GET"])
def get_all_integrated():

    try:

        records = get_integrated_data()

        return jsonify(records)

    except Exception as error:

        return jsonify({
            "error": "Integration failed",
            "details": str(error)
        }), 500


# =========================================================
# GET ONE INTEGRATED VEHICLE
# =========================================================

@app.route(
    "/integrated/<vehicle_no>",
    methods=["GET"]
)
def get_integrated_vehicle(vehicle_no):

    try:

        vehicle_no = clean_vehicle_number(vehicle_no)

        records = get_integrated_data()

        for record in records:

            if record.get("vehicle_no") == vehicle_no:

                return jsonify(record)

        return jsonify({
            "error": "Vehicle not found",
            "vehicle_no": vehicle_no
        }), 404

    except Exception as error:

        return jsonify({
            "error": "Integration failed",
            "details": str(error)
        }), 500


# =========================================================
# START SERVER
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5003,
        debug=True
    )
