# Medication Reconciliation & Conflict Reporting Service

## Architecture Overview
This service is built with **Python (FastAPI)** and **MongoDB**. It facilitates the ingestion of medication lists from multiple sources (EMR, Hospital, Patient) and identifies clinical conflicts.

### Key Design Decisions
- **Normalization:** Incoming drug names are lowercased and trimmed to ensure data consistency.
- **Versioning:** Every ingestion creates a new "Snapshot" rather than overwriting old data, maintaining a longitudinal record.
- **Robustness:** Validation is handled via Pydantic models to ensure malformed payloads are rejected.

---

## MongoDB Schema & Modeling
I implemented a **Denormalized Snapshot Model** to ensure historical data integrity.



### Document Structure (Collection: `snapshots`)
| Field | Type | Description |
| :--- | :--- | :--- |
| `patient_id` | String | Unique identifier for the patient. |
| `timestamp` | DateTime | The exact time the medication list was recorded. |
| `source` | String | Source of truth: `clinic_emr`, `hospital_discharge`, or `patient_reported`. |
| `medications` | Array | List of objects containing `name`, `dosage`, and `status`. |
| `conflicts` | Array | Detected issues (e.g., dosage mismatches or "stopped" drug conflicts). |
| `resolved` | Boolean | Tracks if the conflict has been addressed by a clinician. |

### Indexing Rationale
1. **`patient_id` (Hashed/Ascending):** For high-speed lookups of a specific patient's history.
2. **`timestamp` (Descending):** To quickly retrieve the "Current" medication list.
3. **`resolved` (Filter):** Optimized for the reporting endpoint to filter out addressed conflicts efficiently.

---

## Setup & Running
1. **Install dependencies:** `pip install fastapi uvicorn motor pydantic httpx`
2. **Start the server:** `uvicorn main:app --reload`
3. **Seed the database (20 Patients):** `python seed.py`
4. **Interactive API Docs:** Visit `http://127.0.0.1:8000/docs` to test endpoints.

## AI Usage Disclosure
- **Boilerplate:** AI helped generate FastAPI routing and Pydantic schema structures.
- **Manual Logic:** I manually implemented the conflict detection logic to handle the "stopped vs active" drug requirement.