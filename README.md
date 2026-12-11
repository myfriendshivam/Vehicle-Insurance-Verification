# Vehicle Insurance and Registration Verification System

A decentralized, multi-source vehicle verification prototype that
combines vehicle registration and insurance records from independent
services. It provides a central integration API and a Streamlit
application to check whether a vehicle has an active insurance record,
an expired policy, or no matching insurance record.

> **Implementation scope:** This repository currently implements
> registration and insurance services, REST-based data integration, data
> cleaning/normalization, an insurance-status decision, and report
> storage. OCR-based number-plate recognition, approximate/fuzzy plate
> matching, and theft-database integration are not present in the four
> supplied modules and should be treated as future extensions, not
> completed features.

## Table of Contents

-   [System Architecture](#system-architecture)
-   [Features](#features)
-   [Technology Stack](#technology-stack)
-   [Repository Structure](#repository-structure)
-   [Services and Responsibilities](#services-and-responsibilities)
-   [Data Flow](#data-flow)
-   [Prerequisites](#prerequisites)
-   [Configuration](#configuration)
-   [Installation and Execution](#installation-and-execution)
-   [API Reference](#api-reference)
-   [Insurance Decision Rules](#insurance-decision-rules)
-   [Testing](#testing)
-   [Network and Troubleshooting](#network-and-troubleshooting)
-   [Security and Data Disclaimer](#security-and-data-disclaimer)
-   [Contributors](#contributors)
-   [Future Enhancements](#future-enhancements)

## System Architecture

The application is divided into four independently runnable components.
Person 1 and Person 2 maintain separate SQLite databases and expose
their data through Flask APIs. Person 3 consumes those APIs, maps and
cleans the source records, and exposes an integrated view. Person 4
provides the user interface and reporting functionality.

``` text
       PERSON 1                                  PERSON 2
 Vehicle Registration                         Vehicle Insurance
   registration.db                               insurance.db
        |                                             |
        v                                             v
 Flask API :5001                               Flask API :5002
 GET /vehicles                                 GET /insurance
        |                                             |
        +--------------------+------------------------+
                             |
                             v
                    PERSON 3 - INTEGRATION
                    Fetch source API records
                    Schema matching / mapping
                    Data cleaning / normalization
                    Match on vehicle registration ID
                             |
                             v
                       Flask API :5003
                  /integrated
                  /integrated/<vehicle_no>
                             |
                             v
                    PERSON 4 - STREAMLIT UI
                    Search vehicle registration
                    Display integrated information
                    Determine insurance status
                    Save and view reports
                             |
                             v
                         reports.db
```

All four components can run on separate computers connected to the same
local network, provided their IP and port configuration is correct.

## Features

-   Separate vehicle-registration and insurance data services.
-   SQLite persistence for registration, insurance, and generated
    reports.
-   Flask REST APIs for CRUD operations on registration and insurance
    records.
-   HTTP/JSON communication between the services.
-   Schema mapping for differently named vehicle-number fields.
-   Vehicle-number normalization and text/data cleaning in the
    integration pipeline.
-   Integrated vehicle records exposed through a central API.
-   Streamlit interface to search for a vehicle.
-   Insurance decision based on the available policy record and expiry
    date.
-   Local report storage and report-history display.

## Technology Stack

  Area                    Technology
  ----------------------- ---------------------
  Programming language    Python 3
  Registration API        Flask
  Insurance API           Flask
  Integration API         Flask, Requests
  User interface          Streamlit
  Database                SQLite
  Service communication   REST APIs over HTTP
  Data exchange           JSON

## Repository Structure

``` text
Vehicle-Insurance-Verification/
├── person1/
│   ├── app.py
│   ├── database.py
│   ├── registration.db
│   ├── test_db.py
│   ├── requirements.txt
│   └── README.md
│
├── person2/
│   ├── app.py
│   ├── database.py
│   ├── insurance.db
│   ├── test_db.py
│   ├── requirements.txt
│   └── README.md
│
├── person3/
│   ├── app.py
│   ├── integrated.py
│   ├── config.py
│   └── README.md
│
├── person4/
│   ├── app.py
│   ├── config.py
│   ├── report_db.py
│   ├── requirements.txt
│   └── README.md
│
└── README.md
```

`person3/requirements.txt` is not included in the supplied project
files. Install its dependencies explicitly as shown below, or add a
requirements file containing `Flask` and `requests`.

## Services and Responsibilities

### Person 1 --- Vehicle Registration Service

**Files:** `person1/app.py`, `person1/database.py`,
`person1/registration.db`

-   Stores vehicle registration records in SQLite.
-   Provides endpoints to list, retrieve, add, update, and delete
    vehicle records.
-   Uses `registration_number` as the vehicle identifier.
-   Runs the Flask API on port `5001`.

The registration records include the registration number, vehicle type,
make, model, color, and registration date.

### Person 2 --- Vehicle Insurance Service

**Files:** `person2/app.py`, `person2/database.py`,
`person2/insurance.db`

-   Stores insurance policy records in SQLite.
-   Provides endpoints to list, retrieve, add, update, and delete
    insurance records.
-   Uses `vehicle_no` as the vehicle identifier.
-   Runs the Flask API on port `5002`.

The insurance records include vehicle number, policy number, insurance
company, policy start date, and policy expiry date.

### Person 3 --- Data Integration Service

**Files:** `person3/app.py`, `person3/integrated.py`,
`person3/config.py`

-   Fetches registration records from Person 1 using `GET /vehicles`.
-   Fetches insurance records from Person 2 using `GET /insurance`.
-   Maps source fields into a common schema.
-   Cleans and normalizes vehicle numbers and text fields.
-   Integrates registration and insurance records using the normalized
    vehicle number.
-   Exposes all integrated records and individual vehicle lookup through
    a Flask API on port `5003`.

Person 3 accesses the other services through their APIs; it does not
directly open their SQLite database files.

### Person 4 --- Insurance Decision and Reporting Interface

**Files:** `person4/app.py`, `person4/config.py`, `person4/report_db.py`

-   Provides a Streamlit user interface.
-   Accepts a vehicle registration number from the user.
-   Requests the integrated record from Person 3.
-   Displays vehicle and insurance information.
-   Classifies the insurance status.
-   Stores report entries in a local SQLite database named `reports.db`.
-   Displays previously generated reports.

The Streamlit application normally runs on port `8501`.

## Data Flow

1.  Person 1 serves registration records from its SQLite database.
2.  Person 2 serves insurance records from its SQLite database.
3.  Person 3 requests both datasets over HTTP.
4.  Person 3 maps the source schemas to a common representation and
    normalizes vehicle identifiers.
5.  Person 3 joins registration records with insurance records using the
    normalized vehicle number.
6.  Person 4 requests an integrated record from Person 3.
7.  Person 4 evaluates the insurance expiry date and displays the
    result.
8.  When the user generates a report, Person 4 stores it in
    `reports.db`.

### Schema Mapping

The two source services use different field names for the same vehicle
identifier:

  Source                           Field
  -------------------------------- -----------------------
  Person 1 --- Registration        `registration_number`
  Person 2 --- Insurance           `vehicle_no`
  Person 3 --- Common identifier   `vehicle_no`

Person 3 maps the registration and insurance fields into a unified
record. The integrated record includes vehicle details and, when a
matching policy exists, policy number, insurance company, insurance
start date, and insurance expiry date.

## Prerequisites

-   Python 3.9 or later recommended.
-   `pip`.
-   Git (for cloning the repository).
-   Four terminal sessions if running all services on one computer.
-   If running across multiple computers, all machines must be able to
    communicate over the same network and the configured ports must be
    reachable.

SQLite is included with Python; a separate database server is not
required.

## Configuration

### Person 3: Registration and Insurance Service Addresses

Edit `person3/config.py`:

``` python
PERSON1_IP = "PERSON_1_LAN_IP"
PERSON1_PORT = 5001

PERSON2_IP = "PERSON_2_LAN_IP"
PERSON2_PORT = 5002

PERSON1_API = f"http://{PERSON1_IP}:{PERSON1_PORT}"
PERSON2_API = f"http://{PERSON2_IP}:{PERSON2_PORT}"
```

Replace the placeholders with the actual LAN IP addresses of the
computers running Person 1 and Person 2. If all services run on the same
computer, use `127.0.0.1` for both addresses.

### Person 4: Integration Service Address

Edit `person4/config.py`:

``` python
PERSON3_IP = "PERSON_3_LAN_IP"
PERSON3_PORT = 5003

PERSON3_BASE_URL = f"http://{PERSON3_IP}:{PERSON3_PORT}"
```

Replace the placeholder with the actual LAN IP address of the computer
running Person 3. For a single-computer setup, use `127.0.0.1`.

Do not commit private credentials, real personal data, or
environment-specific secrets to a public repository.

## Installation and Execution

Run each service from its own directory. Keep each service running in
its own terminal.

### 1. Clone the repository

``` bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/<YOUR_REPOSITORY_NAME>.git
cd <YOUR_REPOSITORY_NAME>
```

Replace the placeholders with your GitHub username and repository name.

### 2. Start Person 1 --- Registration API

``` bash
cd person1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If the registration database needs to be created or reset with the
bundled sample data, run:

``` bash
python database.py
```

Start the API:

``` bash
python app.py
```

The service listens on `http://0.0.0.0:5001`.

### 3. Start Person 2 --- Insurance API

Open a second terminal from the repository root:

``` bash
cd person2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If the insurance database needs to be created or reset with the bundled
sample data, run:

``` bash
python database.py
```

Start the API:

``` bash
python app.py
```

The service listens on `http://0.0.0.0:5002`.

### 4. Configure and start Person 3 --- Integration API

Open a third terminal from the repository root and update
`person3/config.py` with the Person 1 and Person 2 addresses.

``` bash
cd person3
python3 -m venv .venv
source .venv/bin/activate
pip install Flask requests
python app.py
```

The service listens on `http://0.0.0.0:5003`.

### 5. Configure and start Person 4 --- Streamlit application

Open a fourth terminal from the repository root and update
`person4/config.py` with the Person 3 address.

``` bash
cd person4
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal, normally:

``` text
http://localhost:8501
```

### Startup Order

Start the services in this order:

1.  Person 1 --- port `5001`
2.  Person 2 --- port `5002`
3.  Person 3 --- port `5003`
4.  Person 4 --- Streamlit, normally port `8501`

Person 3 depends on Person 1 and Person 2. Person 4 depends on Person 3.

## API Reference

The following endpoints are implemented in the supplied Flask
applications.

### Person 1 --- Registration API (`:5001`)

  Method   Endpoint                            Purpose
  -------- ----------------------------------- -----------------------------------
  GET      `/`                                 Service information
  GET      `/health`                           Health check
  GET      `/vehicles`                         Retrieve all registration records
  GET      `/vehicles/<registration_number>`   Retrieve one vehicle
  POST     `/vehicles`                         Add a vehicle
  PUT      `/vehicles/<registration_number>`   Update a vehicle
  DELETE   `/vehicles/<registration_number>`   Delete a vehicle

Example:

``` bash
curl http://127.0.0.1:5001/health
curl http://127.0.0.1:5001/vehicles
curl http://127.0.0.1:5001/vehicles/DL01AB1234
```

### Person 2 --- Insurance API (`:5002`)

  Method   Endpoint                    Purpose
  -------- --------------------------- --------------------------------
  GET      `/health`                   Health check
  GET      `/insurance`                Retrieve all insurance records
  GET      `/insurance/<vehicle_no>`   Retrieve one insurance record
  POST     `/insurance`                Add an insurance record
  PUT      `/insurance/<vehicle_no>`   Update an insurance record
  DELETE   `/insurance/<vehicle_no>`   Delete an insurance record

Example:

``` bash
curl http://127.0.0.1:5002/health
curl http://127.0.0.1:5002/insurance
curl http://127.0.0.1:5002/insurance/DL01AB1234
```

### Person 3 --- Integration API (`:5003`)

  ----------------------------------------------------------------------------
  Method                  Endpoint                     Purpose
  ----------------------- ---------------------------- -----------------------
  GET                     `/`                          Service information

  GET                     `/health`                    Health check

  GET                     `/integrated`                Retrieve all integrated
                                                       records

  GET                     `/integrated/<vehicle_no>`   Retrieve one integrated
                                                       vehicle record
  ----------------------------------------------------------------------------

Example:

``` bash
curl http://127.0.0.1:5003/health
curl http://127.0.0.1:5003/integrated
curl http://127.0.0.1:5003/integrated/DL01AB1234
```

The integration endpoints fetch current source data when requested;
Person 3 does not maintain a separate persistent integrated database in
the supplied implementation.

## Insurance Decision Rules

Person 4 applies the following rules using the policy number and expiry
date returned by Person 3:

  Condition                               Displayed status
  --------------------------------------- -----------------------
  No policy number or no expiry date      `NO INSURANCE RECORD`
  Expiry date is today or in the future   `INSURED`
  Expiry date is before today             `INSURANCE EXPIRED`
  Expiry date cannot be parsed            `UNKNOWN`

The expiry date is expected in `YYYY-MM-DD` format.

A result of `NO INSURANCE RECORD` means no matching insurance record was
returned by the current data sources; it is not, by itself, legal proof
that a vehicle is uninsured.

## Testing

The supplied project includes basic database test scripts for Person 1
and Person 2.

From each module directory, with its virtual environment activated, run:

``` bash
python test_db.py
```

You can also verify that the services are running using their health
endpoints:

``` bash
curl http://127.0.0.1:5001/health
curl http://127.0.0.1:5002/health
curl http://127.0.0.1:5003/health
```

For an end-to-end test, ensure all three APIs are running, verify the IP
configuration, and search for a vehicle number present in the sample
registration data through the Person 4 interface.

## Network and Troubleshooting

**Person 3 cannot fetch Person 1 or Person 2 data** - Confirm both
source Flask applications are running. - Confirm the IP addresses in
`person3/config.py`. - Check that ports `5001` and `5002` are reachable
from the Person 3 computer. - Confirm all computers are on a network
that permits communication between them.

**Person 4 cannot connect to Person 3** - Confirm Person 3 is running on
port `5003`. - Confirm `PERSON3_IP` in `person4/config.py` is correct. -
Check that port `5003` is reachable from the Person 4 computer.

**A vehicle is not found** - Check that the registration number exists
in Person 1's database. - Check the spelling and formatting of the
entered number. - Confirm the registration and insurance services are
returning JSON records.

**Database changes are not visible** - Confirm the application is using
the expected `.db` file in its current working directory. - Run the
database initialization script only when you intend to create or reset
the sample database.

## Security and Data Disclaimer

-   The bundled databases should contain synthetic/demo data only.
    Review them before publishing.
-   Do not upload real vehicle-owner information, policy details,
    credentials, or other sensitive data.
-   The Flask applications are configured with `debug=True` in the
    supplied code. Debug mode is for local development only; disable it
    and use an appropriate production WSGI server before any public
    deployment.
-   The APIs use HTTP in the supplied implementation. Do not expose them
    directly to the public internet without authentication,
    authorization, transport security, input validation, and appropriate
    operational safeguards.
-   This is an academic/prototype verification system. Its output should
    not be treated as an authoritative government, insurer, or legal
    determination.

## Contributors

This project was developed as a four-part collaborative implementation:

  -----------------------------------------------------------------------
  Contributor                         Responsibility
  ----------------------------------- -----------------------------------
  Person 1                            Vehicle registration database and
                                      REST API

  Person 2                            Vehicle insurance database and REST
                                      API

  Person 3                            Multi-source fetching, schema
                                      mapping, data cleaning, and
                                      integration API

  Person 4                            Streamlit interface, insurance
                                      decision logic, and report
                                      management
  -----------------------------------------------------------------------

Update this section with the contributors' names and GitHub profiles
before publishing.

## Future Enhancements

The following are potential extensions beyond the current supplied
implementation:

-   OCR-based vehicle number-plate extraction from images or video.
-   Approximate/fuzzy plate matching to handle OCR substitutions and
    noisy input.
-   Integration with an authorized theft-record data source.
-   Stronger entity resolution across registration, insurance, and theft
    datasets.
-   Authentication and role-based access for service APIs.
-   Automated tests for API contracts and end-to-end integration.
-   Production deployment configuration and centralized logging.
