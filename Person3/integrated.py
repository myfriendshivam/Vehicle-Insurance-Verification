import requests

from Person3.config import PERSON1_API, PERSON2_API


# =========================================================
# PERSON 3 - DATA INTEGRATION LOGIC
# =========================================================
#
# Person 1 -> Registration Service
# Person 2 -> Insurance Service
#
# Pipeline:
#
# Fetch
#   ↓
# Schema Mapping
#   ↓
# Data Cleaning
#   ↓
# Record Integration
#   ↓
# Integrated Data
#
# app.py will use get_integrated_data()
# to expose this data through Person 3's Flask API.
# =========================================================


# =========================================================
# 1. FETCH PERSON 1 REGISTRATION DATA
# =========================================================

def fetch_registration_data():
    """
    Fetch all registration records from Person 1.
    """

    try:

        response = requests.get(
            f"{PERSON1_API}/vehicles",
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        return data

    except requests.RequestException as error:

        print("Error fetching Person 1 registration data:")
        print(error)

        return []


# =========================================================
# 2. FETCH PERSON 2 INSURANCE DATA
# =========================================================

def fetch_insurance_data():
    """
    Fetch all insurance records from Person 2.
    """

    try:

        response = requests.get(
            f"{PERSON2_API}/insurance",
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        return data

    except requests.RequestException as error:

        print("Error fetching Person 2 insurance data:")
        print(error)

        return []


# =========================================================
# 3. PERSON 1 SCHEMA MAPPING
# =========================================================

def map_registration_schema(records):
    """
    Map Person 1's registration schema
    into Person 3's global schema.

    Schema matching:

    Person 1:
        registration_number

                ↓

    Person 3 Global Schema:
        vehicle_no
    """

    mapped_records = []

    for record in records:

        mapped_record = {

            "vehicle_no":
                record.get("registration_number"),

            "vehicle_type":
                record.get("vehicle_type"),

            "make":
                record.get("make"),

            "model":
                record.get("model"),

            "color":
                record.get("color"),

            "registration_date":
                record.get("registration_date")
        }

        mapped_records.append(mapped_record)

    return mapped_records


# =========================================================
# 4. PERSON 2 SCHEMA MAPPING
# =========================================================

def map_insurance_schema(records):
    """
    Map Person 2's insurance schema
    into Person 3's global schema.
    """

    mapped_records = []

    for record in records:

        mapped_record = {

            "vehicle_no":
                record.get("vehicle_no"),

            "policy_number":
                record.get("policy_number"),

            "insurance_company":
                record.get("insurance_company"),

            "insurance_start_date":
                record.get("start_date"),

            "insurance_expiry_date":
                record.get("expiry_date")
        }

        mapped_records.append(mapped_record)

    return mapped_records


# =========================================================
# 5. CLEANING FUNCTIONS
# =========================================================

def clean_vehicle_number(vehicle_no):
    """
    Standardize vehicle registration numbers.

    Example:

    " dl01 ab 1234 "
            ↓
    "DL01AB1234"
    """

    if vehicle_no is None:
        return None

    return (
        vehicle_no
        .strip()
        .replace(" ", "")
        .upper()
    )


def clean_text(value):
    """
    Remove unnecessary leading/trailing spaces.
    """

    if value is None:
        return None

    return value.strip()


# =========================================================
# 6. CLEAN PERSON 1 DATA
# =========================================================

def clean_registration_data(records):
    """
    Clean mapped registration records.
    """

    cleaned_records = []

    for record in records:

        cleaned_record = record.copy()

        cleaned_record["vehicle_no"] = (
            clean_vehicle_number(
                record.get("vehicle_no")
            )
        )

        cleaned_record["vehicle_type"] = (
            clean_text(
                record.get("vehicle_type")
            )
        )

        cleaned_record["make"] = (
            clean_text(
                record.get("make")
            )
        )

        cleaned_record["model"] = (
            clean_text(
                record.get("model")
            )
        )

        cleaned_record["color"] = (
            clean_text(
                record.get("color")
            )
        )

        cleaned_records.append(cleaned_record)

    return cleaned_records


# =========================================================
# 7. CLEAN PERSON 2 DATA
# =========================================================

def clean_insurance_data(records):
    """
    Clean mapped insurance records.
    """

    cleaned_records = []

    for record in records:

        cleaned_record = record.copy()

        cleaned_record["vehicle_no"] = (
            clean_vehicle_number(
                record.get("vehicle_no")
            )
        )

        cleaned_record["policy_number"] = (
            clean_text(
                record.get("policy_number")
            )
        )

        cleaned_record["insurance_company"] = (
            clean_text(
                record.get("insurance_company")
            )
        )

        cleaned_records.append(cleaned_record)

    return cleaned_records


# =========================================================
# 8. INTEGRATE PERSON 1 + PERSON 2 DATA
# =========================================================

def integrate_data(
    registration_records,
    insurance_records
):
    """
    Integrate registration and insurance records
    using vehicle_no as the common attribute.

    Registration records are treated as the
    primary vehicle source.
    """

    integrated_records = []

    # -----------------------------------------------------
    # Build insurance lookup dictionary
    # -----------------------------------------------------

    insurance_lookup = {}

    for insurance in insurance_records:

        vehicle_no = insurance.get("vehicle_no")

        if vehicle_no:

            insurance_lookup[vehicle_no] = insurance


    # -----------------------------------------------------
    # Match each registered vehicle with insurance
    # -----------------------------------------------------

    for registration in registration_records:

        vehicle_no = registration.get("vehicle_no")

        # Start with registration information
        integrated_record = registration.copy()

        # Find matching insurance record
        insurance = insurance_lookup.get(vehicle_no)

        if insurance:

            integrated_record["policy_number"] = (
                insurance.get("policy_number")
            )

            integrated_record["insurance_company"] = (
                insurance.get("insurance_company")
            )

            integrated_record["insurance_start_date"] = (
                insurance.get("insurance_start_date")
            )

            integrated_record["insurance_expiry_date"] = (
                insurance.get("insurance_expiry_date")
            )

        else:

            # Registration exists but matching
            # insurance information does not exist.

            integrated_record["policy_number"] = None

            integrated_record["insurance_company"] = None

            integrated_record["insurance_start_date"] = None

            integrated_record["insurance_expiry_date"] = None


        integrated_records.append(
            integrated_record
        )

    return integrated_records


# =========================================================
# 9. COMPLETE INTEGRATION PIPELINE
# =========================================================

def get_integrated_data():
    """
    Run the complete Person 3 integration pipeline.

    This function will also be called by app.py.

    Person 1 API
          ↓
        Fetch
          ↓
        Mapping
          ↓
        Cleaning
          ↓
       Integration
          ↑
        Cleaning
          ↑
        Mapping
          ↑
        Fetch
          ↑
    Person 2 API
    """

    # -----------------------------------------------------
    # STEP 1: Fetch
    # -----------------------------------------------------

    registration_data = (
        fetch_registration_data()
    )

    insurance_data = (
        fetch_insurance_data()
    )


    # -----------------------------------------------------
    # STEP 2: Schema Mapping
    # -----------------------------------------------------

    mapped_registration = (
        map_registration_schema(
            registration_data
        )
    )

    mapped_insurance = (
        map_insurance_schema(
            insurance_data
        )
    )


    # -----------------------------------------------------
    # STEP 3: Cleaning
    # -----------------------------------------------------

    cleaned_registration = (
        clean_registration_data(
            mapped_registration
        )
    )

    cleaned_insurance = (
        clean_insurance_data(
            mapped_insurance
        )
    )


    # -----------------------------------------------------
    # STEP 4: Integration
    # -----------------------------------------------------

    integrated_records = (
        integrate_data(
            cleaned_registration,
            cleaned_insurance
        )
    )


    return integrated_records


# =========================================================
# 10. RUN DIRECTLY FOR TESTING
# =========================================================

if __name__ == "__main__":

    print("\n========================================")
    print("PERSON 3 - DATA INTEGRATION")
    print("========================================")

    print("\nRunning complete integration pipeline...")


    integrated_records = get_integrated_data()


    # -----------------------------------------------------
    # Display integrated data
    # -----------------------------------------------------

    print("\n========================================")
    print("FINAL INTEGRATED DATA")
    print("========================================")

    for record in integrated_records:

        print(record)


    # -----------------------------------------------------
    # Summary
    # -----------------------------------------------------

    print("\n========================================")
    print("INTEGRATION SUMMARY")
    print("========================================")

    print(
        "Total integrated vehicle records:",
        len(integrated_records)
    )


    print("\n========================================")
    print("PERSON 3 INTEGRATION COMPLETED")
    print("========================================")
