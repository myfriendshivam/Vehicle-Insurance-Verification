# Person 4 - Vehicle Insurance Decision and Reporting System

## 1. Overview

This module is the final application layer of the decentralized
Identification of Uninsured Vehicles project.

The complete system is divided across four laptops:

Person 1 -> Vehicle Registration Service  
Person 2 -> Vehicle Insurance Service  
Person 3 -> Data Integration Service  
Person 4 -> GUI, Decision and Reporting Service

Person 4 does not directly access Person 1 or Person 2.

It communicates only with Person 3's integration API.

---

## 2. Overall Architecture

```text
Person 1
Registration Database
        |
        | Flask REST API
        |
        v
     Person 3
        ^
        |
        | Flask REST API
        |
Person 2
Insurance Database


Person 3
Cleaning + Schema Mapping + Integration
        |
        | Integrated REST API
        |
        v
Person 4
Streamlit GUI
        |
        v
Insurance Decision
        |
        +--------------------+
        |                    |
     INSURED             UNINSURED
                             |
                             v
                      Generate Report
                             |
                             v
                         reports.db
```

---

## 3. Person 4 Responsibilities

Person 4 performs the following tasks:

1. Provides a Streamlit GUI.
2. Accepts a vehicle registration number from the user.
3. Sends an HTTP request to Person 3.
4. Receives integrated registration and insurance information.
5. Displays the integrated vehicle information.
6. Checks the insurance expiry date.
7. Classifies the vehicle as:
   - INSURED
   - INSURANCE EXPIRED
   - NO INSURANCE RECORD
   - UNKNOWN
8. Generates reports for vehicles requiring further action.
9. Stores generated reports in a local SQLite database.
10. Displays previously generated reports.

---

## 4. Technology Stack

- Python
- Streamlit
- requests
- SQLite
- REST API communication

SQLite is included with Python and does not need to be installed
separately.

---

## 5. Folder Structure

```text
person4/
|
|-- app.py
|-- config.py
|-- report_db.py
|-- requirements.txt
|-- README.md
|-- reports.db
|
`-- venv/
```

`reports.db` is automatically created when the application runs.

---

## 6. Person 3 Configuration

Person 4 needs the LAN/Wi-Fi IP address of Person 3.

Edit:

```text
config.py
```

Example:

```python
PERSON3_IP = "192.168.1.20"
PERSON3_PORT = 5003

PERSON3_BASE_URL = (
    f"http://{PERSON3_IP}:{PERSON3_PORT}"
)
```

Replace the example IP address with the actual IP address of
Person 3's laptop.

Person 3 and Person 4 should be connected to the same network.

---

## 7. First-Time Setup

Open a terminal inside the Person 4 folder:

```bash
cd person4
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

### Linux/macOS

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 8. Running Person 4

First ensure that:

- Person 1 service is running.
- Person 2 service is running.
- Person 3 integration service is running.
- Person 3 has the correct Person 1 and Person 2 IP addresses.
- Person 4 has the correct Person 3 IP address.

Then run:

```bash
streamlit run app.py
```

Streamlit normally opens:

```text
http://localhost:8501
```

---

## 9. Search Workflow

The user enters a vehicle number.

Example:

```text
DL01AB1234
```

Person 4 requests:

```text
GET /integrated/DL01AB1234
```

from Person 3.

The data flow is:

```text
User
 |
 v
Person 4
 |
 | GET integrated vehicle
 v
Person 3
 |
 +----> Person 1 Registration Service
 |
 +----> Person 2 Insurance Service
 |
 v
Cleaning + Integration
 |
 v
Integrated JSON
 |
 v
Person 4
 |
 v
Final Decision
```

---

## 10. Decision Logic

### Case 1 - Valid Insurance

If an insurance record exists and:

```text
insurance_expiry_date >= current_date
```

the result is:

```text
INSURED
```

No reporting action is required.

### Case 2 - Expired Insurance

If:

```text
insurance_expiry_date < current_date
```

the result is:

```text
INSURANCE EXPIRED
```

The GUI provides an option to generate a Ministry report.

### Case 3 - No Insurance Record

If no policy number or insurance expiry date is available:

```text
NO INSURANCE RECORD
```

The GUI provides an option to generate a report for further
verification.

### Case 4 - Invalid Date

If the expiry date cannot be interpreted:

```text
UNKNOWN
```

Manual verification is recommended.

---

## 11. Reporting

For an expired insurance record or missing insurance record,
Person 4 can generate a report.

Reports are stored in:

```text
reports.db
```

The reports table contains:

```text
id
vehicle_no
reason
report_time
status
```

Example:

```text
Report ID: 1
Vehicle Number: DL01AB1234
Reason: Insurance expired
Report Time: 2026-09-17 16:20:00
Status: REPORTED
```

The Streamlit application also provides a section for viewing
generated reports.

In this prototype, the Ministry reporting destination is simulated
using the local reports database.

---

## 12. Demo Sequence

Start the services in the following order:

```text
1. Person 1
2. Person 2
3. Person 3
4. Person 4
```

Then demonstrate:

### Test 1

Search for a vehicle with valid insurance.

Expected result:

```text
VEHICLE IS INSURED
```

### Test 2

Search for a vehicle with expired insurance.

Expected result:

```text
INSURANCE EXPIRED
```

Generate a report.

### Test 3

Search for a registered vehicle without an insurance record.

Expected result:

```text
NO INSURANCE RECORD
```

Generate a report.

### Test 4

Search for a completely unknown vehicle.

Expected result:

```text
Vehicle not found
```

Finally, open:

```text
Reported Vehicles
-> View Reports Generated for Ministry
```

and demonstrate that the generated reports were stored.

---

## 13. Common Errors

### Unable to connect to Person 3

Check that Person 3's Flask server is running.

Also verify the IP address in:

```text
config.py
```

### Connection Refused

Possible reasons:

- Person 3 is not running.
- Wrong IP address.
- Wrong port.
- Devices are not connected to the same network.
- Firewall is blocking the connection.

### Find Person 3 IP Address

On Linux:

```bash
hostname -I
```

On macOS:

```bash
ipconfig getifaddr en0
```

### Streamlit Port Already in Use

Run on another port:

```bash
streamlit run app.py --server.port 8502
```

---

## 14. Important Design Decision

Person 4 does not directly communicate with Person 1 or Person 2.

Person 3 acts as the integration layer.

Therefore:

```text
Person 1 ----\
              \
               -> Person 3 -> Person 4
              /
Person 2 ----/
```

This keeps data integration separate from application-level
decision making.

Person 3 is responsible for:

- Fetching source data
- Schema mapping
- Cleaning
- Integration

Person 4 is responsible for:

- User interface
- Vehicle search
- Displaying integrated information
- Insurance decision logic
- Report generation
- Report history

---

## 15. Final System

The project demonstrates decentralized data integration because
the registration source, insurance source, integration service and
final application can operate on separate laptops and communicate
through REST APIs over the network.
