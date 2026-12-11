import streamlit as st
import requests

from datetime import datetime

from config import PERSON3_BASE_URL
from report_db import create_database, create_report, get_reports


# =========================================================
# INITIALIZE REPORT DATABASE
# =========================================================

create_database()


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Vehicle Insurance Checker",
    page_icon="🚗",
    layout="centered"
)


# =========================================================
# DECISION LOGIC
# =========================================================

def make_insurance_decision(data):
    """
    Determine the current insurance status of a vehicle.

    Possible results:
    1. INSURED
    2. INSURANCE EXPIRED
    3. NO INSURANCE RECORD
    4. UNKNOWN
    """

    policy_number = data.get("policy_number")
    expiry_date = data.get("insurance_expiry_date")

    # No insurance information available
    if not policy_number or not expiry_date:
        return {
            "status": "NO INSURANCE RECORD",
            "message": "No valid insurance record was found for this vehicle."
        }

    # Check insurance expiry date
    try:

        expiry = datetime.strptime(
            expiry_date,
            "%Y-%m-%d"
        ).date()

        today = datetime.now().date()

        if expiry >= today:

            return {
                "status": "INSURED",
                "message": f"Insurance is valid until {expiry_date}."
            }

        else:

            return {
                "status": "INSURANCE EXPIRED",
                "message": f"Insurance expired on {expiry_date}."
            }

    except (ValueError, TypeError):

        return {
            "status": "UNKNOWN",
            "message": "Insurance expiry date could not be interpreted."
        }


# =========================================================
# PAGE TITLE
# =========================================================

st.title("🚗 Identification of Uninsured Vehicles")

st.write(
    "Search for a vehicle using its registration number. "
    "The system retrieves integrated registration and insurance "
    "information and determines the current insurance status."
)

st.divider()


# =========================================================
# VEHICLE SEARCH
# =========================================================

vehicle_number = st.text_input(
    "Enter Vehicle Number",
    placeholder="Example: DL01AB1234"
)

search_button = st.button(
    "🔍 Search Vehicle",
    type="primary",
    use_container_width=True
)


# =========================================================
# SEARCH VEHICLE
# =========================================================

if search_button:

    # Normalize vehicle number
    vehicle_number = vehicle_number.strip().upper()
    vehicle_number = vehicle_number.replace(" ", "")

    if not vehicle_number:

        st.warning("Please enter a vehicle number.")

    else:

        try:

            # ---------------------------------------------
            # Call Person 3 Integration API
            # ---------------------------------------------

            url = f"{PERSON3_BASE_URL}/integrated/{vehicle_number}"

            with st.spinner(
                "Fetching integrated vehicle information..."
            ):

                response = requests.get(
                    url,
                    timeout=5
                )

            # =============================================
            # VEHICLE FOUND
            # =============================================

            if response.status_code == 200:

                data = response.json()

                st.success("Vehicle found successfully.")

                # =========================================
                # VEHICLE INFORMATION
                # =========================================

                st.subheader("🚘 Vehicle Information")

                st.write(
                    "**Vehicle Number:**",
                    data.get("vehicle_no") or "N/A"
                )

                st.write(
                    "**Vehicle Type:**",
                    data.get("vehicle_type") or "N/A"
                )

                st.write(
                    "**Make:**",
                    data.get("make") or "N/A"
                )

                st.write(
                    "**Model:**",
                    data.get("model") or "N/A"
                )

                st.write(
                    "**Color:**",
                    data.get("color") or "N/A"
                )

                st.write(
                    "**Registration Date:**",
                    data.get("registration_date") or "N/A"
                )

                st.divider()

                # =========================================
                # INSURANCE INFORMATION
                # =========================================

                st.subheader("📄 Insurance Information")

                st.write(
                    "**Policy Number:**",
                    data.get("policy_number") or "No record"
                )

                st.write(
                    "**Insurance Company:**",
                    data.get("insurance_company") or "No record"
                )

                st.write(
                    "**Insurance Start Date:**",
                    data.get("insurance_start_date") or "No record"
                )

                st.write(
                    "**Insurance Expiry Date:**",
                    data.get("insurance_expiry_date") or "No record"
                )

                st.divider()

                # =========================================
                # PERSON 4 DECISION LOGIC
                # =========================================

                st.subheader("⚖️ Final Decision")

                decision = make_insurance_decision(data)

                status = decision["status"]
                message = decision["message"]

                # -----------------------------------------
                # INSURED
                # -----------------------------------------

                if status == "INSURED":

                    st.success(
                        f"🟢 VEHICLE IS INSURED\n\n{message}"
                    )

                    st.info(
                        "No reporting action is required "
                        "for this vehicle."
                    )

                # -----------------------------------------
                # INSURANCE EXPIRED
                # -----------------------------------------

                elif status == "INSURANCE EXPIRED":

                    st.error(
                        f"🔴 INSURANCE EXPIRED\n\n{message}"
                    )

                    st.warning(
                        "This vehicle is currently considered "
                        "uninsured."
                    )

                    if st.button(
                        "🚨 Generate Ministry Report",
                        key="report_expired",
                        use_container_width=True
                    ):

                        try:

                            report_id = create_report(
                                data.get("vehicle_no"),
                                "Insurance expired"
                            )

                            st.success(
                                "Report generated and stored "
                                "successfully.\n\n"
                                f"Report ID: {report_id}"
                            )

                        except Exception as error:

                            st.error(
                                f"Unable to create report: {error}"
                            )

                # -----------------------------------------
                # NO INSURANCE RECORD
                # -----------------------------------------

                elif status == "NO INSURANCE RECORD":

                    st.error(
                        f"🔴 NO INSURANCE RECORD\n\n{message}"
                    )

                    st.warning(
                        "This vehicle may be uninsured and "
                        "requires further verification."
                    )

                    if st.button(
                        "🚨 Generate Ministry Report",
                        key="report_missing",
                        use_container_width=True
                    ):

                        try:

                            report_id = create_report(
                                data.get("vehicle_no"),
                                "No insurance record found"
                            )

                            st.success(
                                "Report generated and stored "
                                "successfully.\n\n"
                                f"Report ID: {report_id}"
                            )

                        except Exception as error:

                            st.error(
                                f"Unable to create report: {error}"
                            )

                # -----------------------------------------
                # UNKNOWN
                # -----------------------------------------

                else:

                    st.warning(
                        f"🟡 STATUS UNKNOWN\n\n{message}"
                    )

                    st.info(
                        "Manual verification of the insurance "
                        "information is recommended."
                    )

            # =============================================
            # VEHICLE NOT FOUND
            # =============================================

            elif response.status_code == 404:

                st.error(
                    f"Vehicle '{vehicle_number}' was not found "
                    "in the integrated system."
                )

            # =============================================
            # OTHER PERSON 3 ERROR
            # =============================================

            else:

                st.error(
                    "Person 3 integration service returned "
                    "an error.\n\n"
                    f"HTTP Status Code: {response.status_code}"
                )

        # =================================================
        # CONNECTION ERROR
        # =================================================

        except requests.exceptions.ConnectionError:

            st.error(
                "Unable to connect to Person 3 integration service.\n\n"
                "Please check:\n"
                "- Person 3 Flask server is running.\n"
                "- Person 3 and Person 4 are on the same network.\n"
                "- PERSON3_IP in config.py is correct.\n"
                "- Port 5003 is accessible."
            )

        # =================================================
        # TIMEOUT
        # =================================================

        except requests.exceptions.Timeout:

            st.error(
                "Person 3 integration service took too long "
                "to respond."
            )

        # =================================================
        # INVALID JSON
        # =================================================

        except requests.exceptions.JSONDecodeError:

            st.error(
                "Person 3 returned an invalid JSON response."
            )

        # =================================================
        # OTHER NETWORK ERROR
        # =================================================

        except requests.exceptions.RequestException as error:

            st.error(
                "Network error while communicating with "
                f"Person 3: {error}"
            )


# =========================================================
# REPORTED VEHICLES
# =========================================================

st.divider()

st.subheader("🚨 Reported Vehicles")

with st.expander("View Reports Generated for Ministry"):

    try:

        reports = get_reports()

        if not reports:

            st.info(
                "No vehicles have been reported yet."
            )

        else:

            st.write(
                f"**Total Reports:** {len(reports)}"
            )

            for report in reports:

                st.markdown(
                    f"""
**Report ID:** {report['id']}  
**Vehicle Number:** {report['vehicle_no']}  
**Reason:** {report['reason']}  
**Report Time:** {report['report_time']}  
**Status:** {report['status']}
                    """
                )

                st.divider()

    except Exception as error:

        st.error(
            f"Unable to load reports: {error}"
        )
