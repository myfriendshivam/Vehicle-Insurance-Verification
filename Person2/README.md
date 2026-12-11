# Person 2 - Vehicle Insurance Service

## Project Overview

This module is Person 2's part of the decentralised Uninsured Vehicle Identification project.

The overall system uses multiple independent data sources running on different laptops. These services communicate using REST APIs over the local network.

Person 2 is responsible for maintaining and exposing vehicle insurance information.

The service uses:

- Python
- SQLite
- Flask
- REST APIs
- JSON for data exchange

---

## Person 2 Responsibility

Person 2 maintains the Vehicle Insurance database.

For each vehicle, the database stores:

- Vehicle number
- Policy number
- Insurance company
- Insurance start date
- Insurance expiry date

The insurance information is exposed through a Flask REST API so that Person 3 can retrieve it over the network.

---

## Database Schema

Database:

`insurance.db`

Table:

`insurance`

Schema:

| Attribute | Description |
|---|---|
| vehicle_no | Vehicle registration number and primary key |
| policy_number | Insurance policy number |
| insurance_company | Name of insurance provider |
| start_date | Starting date of insurance policy |
| expiry_date | Expiry date of insurance policy |

Example:

```text
vehicle_no       : DL01AB1234
policy_number    : POL1001
insurance_company: ICICI Lombard
start_date       : 2025-04-15
expiry_date      : 2027-04-14
```

---

## Integration with Person 1

Person 1 maintains the Vehicle Registration database.

Person 1 uses:

```text
registration_number
```

Person 2 uses:

```text
vehicle_no
```

Although the attribute names are different, they represent the same vehicle identifier.

Example:

```text
Person 1                         Person 2

registration_number             vehicle_no
DL01AB1234          <---->       DL01AB1234
```

Person 3 can use this common value to integrate the two heterogeneous data sources.

---

## Folder Structure

```text
person2/
│
├── app.py
├── database.py
├── insurance.db
├── test_db.py
├── requirements.txt
└── README.md
```

### app.py

Runs the Flask REST API and provides GET, POST, PUT and DELETE operations.

### database.py

Creates the SQLite insurance database and inserts initial sample records.

### insurance.db

SQLite database containing vehicle insurance information.

### test_db.py

Simple script used to verify that insurance records are stored correctly.

### requirements.txt

Contains the Python dependencies required to run the service.

---

## First-Time Setup

Open a terminal inside the `person2` directory.

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

### Linux / Ubuntu / macOS

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If `insurance.db` is already present, there is no need to recreate the database.

If the database needs to be created again, run:

```bash
python3 database.py
```

To verify the database:

```bash
python3 test_db.py
```

---

## Starting Person 2 Service

Activate the virtual environment:

```bash
source venv/bin/activate
```

Start Flask:

```bash
python3 app.py
```

The service runs on port:

```text
5002
```

Flask is configured using:

```python
host="0.0.0.0"
port=5002
```

Therefore, the service can be accessed both locally and by other laptops on the same network.

---

## Local Testing

Health check:

```text
http://127.0.0.1:5002/health
```

Get all insurance records:

```text
http://127.0.0.1:5002/insurance
```

Get one vehicle:

```text
http://127.0.0.1:5002/insurance/DL01AB1234
```

---

## REST API Endpoints

### Health Check

```text
GET /health
```

Checks whether Person 2's Flask service is running.

---

### Get All Insurance Records

```text
GET /insurance
```

Returns all insurance records.

---

### Get One Insurance Record

```text
GET /insurance/<vehicle_no>
```

Example:

```text
GET /insurance/DL01AB1234
```

---

### Add Insurance Record

```text
POST /insurance
```

Example JSON:

```json
{
    "vehicle_no": "DL05JK7890",
    "policy_number": "POL1005",
    "insurance_company": "New India Assurance",
    "start_date": "2026-09-01",
    "expiry_date": "2027-08-31"
}
```

---

### Update Insurance Record

```text
PUT /insurance/<vehicle_no>
```

Example:

```text
PUT /insurance/DL05JK7890
```

Example JSON:

```json
{
    "policy_number": "POL2005",
    "insurance_company": "Tata AIG",
    "start_date": "2026-10-01",
    "expiry_date": "2027-09-30"
}
```

---

### Delete Insurance Record

```text
DELETE /insurance/<vehicle_no>
```

Example:

```text
DELETE /insurance/DL05JK7890
```

---

## Decentralised Network Setup

`127.0.0.1` can only be used on Person 2's own laptop.

For Person 3 to access this service, Person 3 must use Person 2's LAN/Wi-Fi IP address.

Find the IP address on Ubuntu/Linux using:

```bash
hostname -I
```

On macOS:

```bash
ipconfig getifaddr en0
```

For example, if Person 2's IP is:

```text
192.168.1.8
```

Person 3 can access:

```text
http://192.168.1.8:5002/health
```

and:

```text
http://192.168.1.8:5002/insurance
```

IMPORTANT: The LAN IP may change when connecting to a different Wi-Fi network. Always check the current IP before running the final decentralised system.

All participating laptops should be connected to the same network.

---

## Person 3 Integration

Person 3 should fetch insurance information using Person 2's REST API.

Person 3 should NOT directly access `insurance.db`.

Conceptually:

```text
Person 2

insurance.db
     |
     v
Flask REST API
     |
     | HTTP / JSON
     v
Person 3 Integration Service
```

Person 3 can retrieve all insurance records using:

```text
GET http://<PERSON2-IP>:5002/insurance
```

Person 3 should map:

```text
Person 1: registration_number
Person 2: vehicle_no
```

because both attributes identify the same vehicle.

---

## CRUD Demonstration

The Person 2 service supports complete CRUD operations:

```text
CREATE  -> POST
READ    -> GET
UPDATE  -> PUT
DELETE  -> DELETE
```

During the project demonstration, an insurance record can be inserted, modified or deleted through the Person 2 API.

Person 3 can then fetch the data again to observe the updated information.

This demonstrates that Person 2 is an independent data source rather than a static copy of data stored by Person 3.

---

## Final Architecture

```text
Person 1 Laptop
Registration Database
       |
       | REST API
       |
       v
Person 3 Laptop
Data Cleaning + Integration
       ^
       |
       | REST API
       |
Person 2 Laptop
Insurance Database
```

Person 4 will use the integrated information produced by Person 3 for the final vehicle identification/reporting part of the system.

---

## Person 2 Summary

Person 2 provides an independent Vehicle Insurance data source.

The module:

1. Stores insurance information using SQLite.
2. Exposes the information through Flask REST APIs.
3. Supports complete CRUD operations.
4. Runs independently on Person 2's laptop.
5. Can be accessed over the LAN by Person 3.
6. Uses `vehicle_no` as the common vehicle identifier for integration with Person 1.
