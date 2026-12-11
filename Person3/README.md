# Person 3 - Data Integration Service

## Project: Identification of Uninsured Vehicles

This module represents **Person 3** in the decentralized vehicle data integration system.

Person 1 maintains the **Vehicle Registration Database** and Person 2 maintains the **Vehicle Insurance Database** on separate laptops.

Person 3 does **not directly access their SQLite database files**.

Instead, Person 3 communicates with Person 1 and Person 2 through their **Flask REST APIs**, performs schema matching, schema mapping, data cleaning and record integration, and exposes the final integrated data through another Flask REST API for Person 4.

---

# Overall Architecture

```text
Person 1 Laptop                         Person 2 Laptop
Registration Database                   Insurance Database
      │                                       │
      ▼                                       ▼
Flask REST API :5001                   Flask REST API :5002
      │                                       │
      │ GET /vehicles                         │ GET /insurance
      │                                       │
      └───────────────┐       ┌───────────────┘
                      ▼       ▼
                    PERSON 3
                       │
                       ▼
                  API Fetching
                       │
                       ▼
                 Schema Matching
                       │
                       ▼
                  Schema Mapping
                       │
                       ▼
                   Data Cleaning
                       │
                       ▼
                  Record Matching
                       │
                       ▼
                 Data Integration
                       │
                       ▼
                Global / Unified View
                       │
                       ▼
                Flask REST API :5003
                       │
                       ▼
                  Person 4 Laptop
```

---

# Person 3 Responsibilities

Person 3 performs the following tasks:

1. Fetch registration data from Person 1 through REST API.
2. Fetch insurance data from Person 2 through REST API.
3. Perform schema matching.
4. Map heterogeneous schemas into a common/global schema.
5. Clean and standardize incoming data.
6. Match records using the common vehicle identifier.
7. Integrate registration and insurance information.
8. Expose the integrated data through a Flask REST API for Person 4.

---

# Technologies Used

- Python 3
- Flask
- Requests
- REST APIs
- JSON

Person 3 does not directly access Person 1 or Person 2's SQLite databases.

---

# Folder Structure

```text
person3/
│
├── app.py
├── config.py
├── integrated.py
├── requirements.txt
└── README.md
```

### app.py

Runs Person 3's Flask REST API.

It exposes the integrated data so that Person 4 can access it over the network.

### config.py

Stores Person 1 and Person 2's LAN IP addresses and ports.

This allows IP addresses to be changed without modifying the integration logic.

### integrated.py

Contains the main integration pipeline:

```text
Fetch
  ↓
Schema Mapping
  ↓
Cleaning
  ↓
Record Matching
  ↓
Integration
```

### requirements.txt

Contains the external Python packages required by Person 3.

---

# Source Schemas

## Person 1 - Vehicle Registration

Person 1 provides registration information containing:

```text
registration_number
vehicle_type
make
model
color
registration_date
```

Example:

```json
{
    "registration_number": "DL01AB1234",
    "vehicle_type": "Car",
    "make": "Hyundai",
    "model": "Creta",
    "color": "White",
    "registration_date": "2021-04-15"
}
```

---

## Person 2 - Vehicle Insurance

Person 2 provides insurance information containing:

```text
vehicle_no
policy_number
insurance_company
start_date
expiry_date
```

Example:

```json
{
    "vehicle_no": "DL01AB1234",
    "policy_number": "POL1001",
    "insurance_company": "ICICI Lombard",
    "start_date": "2025-04-15",
    "expiry_date": "2027-04-14"
}
```

---

# Schema Matching

The two sources use different attribute names for the same real-world concept.

```text
Person 1                   Person 2

registration_number   <->  vehicle_no
```

Both attributes represent the vehicle registration number.

Person 3 identifies this semantic relationship during schema matching.

---

# Schema Mapping

Person 3 maps both source schemas into a common/global schema.

The important mapping is:

```text
Person 1
registration_number
        │
        ▼
     vehicle_no
        ▲
        │
Person 2
vehicle_no
```

The global schema used by Person 3 contains:

```text
vehicle_no
vehicle_type
make
model
color
registration_date
policy_number
insurance_company
insurance_start_date
insurance_expiry_date
```

The following Person 2 fields are also renamed for clarity:

```text
start_date  -> insurance_start_date

expiry_date -> insurance_expiry_date
```

---

# Data Cleaning

Before matching records, Person 3 standardizes incoming data.

For example:

```text
" dl01 ab 1234 "
        ↓
"DL01AB1234"
```

Vehicle numbers are:

- stripped of unnecessary leading/trailing spaces
- internal spaces are removed
- converted to uppercase

Text attributes such as vehicle type, make, model, color, policy number and insurance company are also stripped of unnecessary leading/trailing spaces.

This prevents formatting differences from causing incorrect record matching.

---

# Record Integration

After schema mapping and cleaning, Person 3 matches records using:

```text
vehicle_no
```

For example:

```text
Person 1

vehicle_no = DL01AB1234
make       = Hyundai
model      = Creta

             +

Person 2

vehicle_no        = DL01AB1234
policy_number     = POL1001
insurance_company = ICICI Lombard

             ↓

Person 3 Integrated Record
```

Result:

```json
{
    "vehicle_no": "DL01AB1234",
    "vehicle_type": "Car",
    "make": "Hyundai",
    "model": "Creta",
    "color": "White",
    "registration_date": "2021-04-15",
    "policy_number": "POL1001",
    "insurance_company": "ICICI Lombard",
    "insurance_start_date": "2025-04-15",
    "insurance_expiry_date": "2027-04-14"
}
```

---

# Vehicle Without Insurance Record

Person 1's registration database is treated as the primary vehicle source.

Therefore, if a vehicle exists in Person 1 but no matching insurance record exists in Person 2, the vehicle is still included.

Example:

```json
{
    "vehicle_no": "DL02CD5678",
    "vehicle_type": "Car",
    "make": "Honda",
    "model": "City",
    "color": "Black",
    "registration_date": "2022-01-10",
    "policy_number": null,
    "insurance_company": null,
    "insurance_start_date": null,
    "insurance_expiry_date": null
}
```

This allows the later stages of the project to identify vehicles for which insurance information is unavailable.

---

# API Configuration

Open:

```text
config.py
```

Set Person 1 and Person 2's current LAN IP addresses.

Example:

```python
PERSON1_IP = "192.168.1.5"
PERSON1_PORT = 5001

PERSON2_IP = "192.168.1.6"
PERSON2_PORT = 5002

PERSON1_API = f"http://{PERSON1_IP}:{PERSON1_PORT}"
PERSON2_API = f"http://{PERSON2_IP}:{PERSON2_PORT}"
```

Replace the example IP addresses with the actual LAN IP addresses of Person 1 and Person 2.

All laptops should be reachable over the same local network.

---

# First-Time Setup

Open a terminal inside the Person 3 folder.

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# requirements.txt

The file should contain:

```text
Flask
requests
```

---

# Running the Decentralized System

The services should normally be started in the following order.

## 1. Start Person 1

On Person 1's laptop:

```bash
python3 app.py
```

Person 1 provides the registration API on port:

```text
5001
```

---

## 2. Start Person 2

On Person 2's laptop:

```bash
python3 app.py
```

Person 2 provides the insurance API on port:

```text
5002
```

---

## 3. Configure Person 3

On Person 3's laptop, update `config.py` with Person 1 and Person 2's current LAN IP addresses.

---

## 4. Test Integration Logic

Person 3's integration logic can be tested independently using:

```bash
python3 integrated.py
```

This should fetch, map, clean and integrate the source data.

---

## 5. Start Person 3 Flask Service

Run:

```bash
python3 app.py
```

Person 3 runs on:

```text
0.0.0.0:5003
```

---

# Person 3 API Endpoints

## Health Check

```text
GET /health
```

Example:

```text
http://127.0.0.1:5003/health
```

Expected response:

```json
{
    "service": "Person 3 Integration API",
    "status": "ok"
}
```

---

## Get All Integrated Vehicles

```text
GET /integrated
```

Example:

```text
http://127.0.0.1:5003/integrated
```

This dynamically fetches Person 1 and Person 2's data, performs the integration pipeline and returns the integrated records as JSON.

---

## Get One Vehicle

```text
GET /integrated/<vehicle_no>
```

Example:

```text
http://127.0.0.1:5003/integrated/DL01AB1234
```

This returns the integrated information for one vehicle.

---

# Person 4 Access

Person 4 should access Person 3 using **Person 3's LAN IP**, not `127.0.0.1`.

Person 3 can check the LAN IP on Ubuntu using:

```bash
hostname -I
```

For example, if Person 3's IP is:

```text
192.168.1.10
```

Person 4 can request:

```text
http://192.168.1.10:5003/integrated
```

The final communication therefore becomes:

```text
Person 1 ──REST API──┐
                     ▼
                  Person 3
                     │
Person 2 ──REST API──┘
                     │
                     │ Integrated REST API
                     ▼
                  Person 4
```

---

# Virtualized Integration

The current implementation uses a **virtualized integration approach**.

Person 3 does not permanently copy Person 1 and Person 2's databases.

When a request is made to:

```text
GET /integrated
```

Person 3:

```text
Receives Request
      ↓
Fetches Person 1 Data
      ↓
Fetches Person 2 Data
      ↓
Schema Mapping
      ↓
Cleaning
      ↓
Record Integration
      ↓
Returns Current Integrated View
```

Therefore, changes made by Person 1 or Person 2 can appear in subsequent integration requests without manually copying their SQLite database files.

---

# Common Errors

## Connection Refused

Example:

```text
ConnectionRefusedError
```

Check:

1. Person 1 and Person 2 Flask servers are running.
2. `config.py` contains the correct IP addresses.
3. Ports `5001` and `5002` are correct.
4. The laptops are reachable over the network.

---

## Person 3 Works Locally but Person 4 Cannot Connect

Make sure Person 3 runs Flask using:

```python
app.run(
    host="0.0.0.0",
    port=5003,
    debug=True
)
```

Person 4 must use Person 3's LAN IP:

```text
http://PERSON3_IP:5003/integrated
```

and not:

```text
http://127.0.0.1:5003/integrated
```

`127.0.0.1` always refers to the machine making the request.

---

## IP Address Changed

LAN IP addresses may change after reconnecting to Wi-Fi or a hotspot.

Check the new IP address and update only:

```text
config.py
```

No changes to the integration logic should be necessary.

---

# Final Person 3 Workflow

```text
Person 1 Registration DB
          │
          ▼
     Flask REST API
          │
          ▼
       Person 3
          │
          ├── API Fetching
          │
          ├── Schema Matching
          │
          ├── Schema Mapping
          │
          ├── Data Cleaning
          │
          ├── Record Matching
          │
          └── Data Integration
          │
          ▼
  Integrated Global View
          │
          ▼
   Flask REST API :5003
          │
          ▼
       Person 4
          ▲
          │
       Person 3
          ▲
          │
     Flask REST API
          ▲
          │
Person 2 Insurance DB
```

---

# Summary

Person 3 acts as the **data integration layer** of the decentralized system.

It does not directly access the databases maintained by Person 1 and Person 2.

Instead, it:

```text
Fetches remote data through APIs
              ↓
Performs schema matching and mapping
              ↓
Cleans and standardizes the data
              ↓
Matches records using vehicle_no
              ↓
Creates an integrated global view
              ↓
Exposes the result through Flask
              ↓
Person 4 consumes the integrated data
```

This keeps the individual data sources decentralized while providing a unified view of vehicle registration and insurance information.
