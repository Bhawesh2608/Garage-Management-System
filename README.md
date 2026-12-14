# Garage Management System

A command-line application built in Python 3 to manage the end-to-end workflow of an automotive repair garage—from vehicle check-in and inventory tracking to job progression, billing, and service history—backed by automatic JSON persistence.

## Features

1. **Vehicle Management:** Register vehicles with automatic registration number normalization (e.g., `rj 14 ab-1234` $\rightarrow$ `RJ14AB1234`), duplicate prevention, and instant lookup.
2. **Inventory & Parts Control:** Add parts with pricing and stock quantities. Encapsulated stock tracking ensures quantities cannot drop below zero or accept invalid values.
3. **Job Cards:** Open repair job cards linked to registered vehicles with auto-incrementing numeric IDs and timestamps.
4. **Linear Status Workflow:** Advance job cards strictly one stage at a time through fixed stages:
   `Received` $\rightarrow$ `Inspected` $\rightarrow$ `In Repair` $\rightarrow$ `Ready` $\rightarrow$ `Delivered`
5. **Parts Allocation:** Assign parts from inventory to active job cards, automatically deducting stock and locking in historical part prices at the time of service.
6. **Itemized Billing:** Calculate total repair costs (parts cost + labour) once a job reaches `Ready` status and print itemized bills.
7. **Service History:** View complete past and active repair records for any registered vehicle.
8. **Data Persistence:** All vehicles, parts, and job cards are automatically serialized and saved to `garage_data.json` after every change.

---

## Project Structure

```text
garage_starter/
├── main.py              # CLI menu loop, user prompts, and formatted output
├── garage.py            # Core Garage class, business rules, and state persistence
├── models.py            # Domain models (Vehicle, JobCard, Part) and GarageError
├── helpers.py           # Input validation, reg_no formatting, timestamps, JSON I/O
├── test_garage.py       # Comprehensive unit and persistence test suite
└── garage_data.json     # Auto-generated JSON database (created on first run)
```

---

## Requirements

* **Python 3.6+** (uses only the Python standard library; no external `pip` packages required).

---

## How to Run

1. Open a terminal inside the project directory (`garage_starter`).
2. Start the interactive CLI application:
   ```bash
   python main.py
   ```
   *(On some systems, use `python3 main.py`.)*

### Menu Options
* **1. Register vehicle** — Add a new car (`reg_no`, `model`, `owner`, `phone`).
* **2. Find vehicle** — Look up a registered vehicle by registration number.
* **3. Add part to stock** — Add a new part with price and initial stock count.
* **4. Open job** — Create a new job card for a registered vehicle.
* **5. Update job status** — Advance a job card to its next workflow stage.
* **6. Add part to job** — Deduct stock and record a part on an open job card.
* **7. Make bill** — Add labour charges to a `Ready` job and print the itemized bill.
* **8. Service history** — List all past and current job cards for a vehicle.
* **0. Exit** — Close the application.

---

## Running Tests

To run the automated test suite verifying business rules, error handling (`GarageError`), and restart persistence:

```bash
python test_garage.py
```

The test suite uses an isolated temporary file (`test_garage_data.json`) and cleans it up automatically upon completion without affecting `garage_data.json`.

