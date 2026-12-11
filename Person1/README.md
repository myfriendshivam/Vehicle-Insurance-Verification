# Person 1 - Vehicle Registration Service

## Purpose

This component represents the Vehicle Registration data source for the
decentralized Uninsured Vehicle Identification system.

Vehicle registration information is stored locally using SQLite and is
exposed to other components through a Flask REST API.

The registration number is used as the vehicle identifier and can later
be matched with corresponding records from other data sources.

---

## Technology Used

- Python
- SQLite
- Flask
- REST API

---

## Project Files

- `app.py` - Flask REST API
- `database.py` - Creates the SQLite database and inserts initial data
- `registration.db` - Vehicle registration database
- `test_db.py` - Simple database lookup test
- `requirements.txt` - Python dependencies

---

## First-Time Setup

Open a terminal inside the Person 1 folder.

Create a virtual environment:

```bash
python3 -m venv venv
