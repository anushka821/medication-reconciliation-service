from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import uuid

app = FastAPI()
client = AsyncIOMotorClient("mongodb://localhost:27017")
db = client.medication_db

# --- Models ---
class Medication(BaseModel):
    name: str
    dosage: str
    status: str = "active"  # "active" or "stopped"

class MedicationIngest(BaseModel):
    patient_id: str
    source: str  # clinic_emr, hospital_discharge, patient_reported
    medications: List[Medication]

# --- Logic: Normalization & Conflict Detection ---
def normalize_med(name: str):
    return name.lower().strip()

def detect_conflicts(current_meds: List[Medication], new_meds: List[Medication]):
    conflicts = []
    current_map = {normalize_med(m.name): m for m in current_meds}
    
    for med in new_meds:
        norm_name = normalize_med(med.name)
        if norm_name in current_map:
            # Conflict 1: Same drug, different dose
            if current_map[norm_name].dosage != med.dosage:
                conflicts.append({
                    "type": "dosage_mismatch",
                    "drug": norm_name,
                    "details": f"Existing: {current_map[norm_name].dosage}, New: {med.dosage}"
                })
        
        # Conflict 2: Medication explicitly stopped in another source
        if med.status == "stopped" and norm_name in current_map:
             conflicts.append({
                "type": "status_conflict",
                "drug": norm_name,
                "details": "Marked as stopped in new source but active in record."
            })
            
    return conflicts

# --- Endpoints ---
@app.post("/ingest")
async def ingest_medications(data: MedicationIngest):
    # Fetch existing longitudinal record
    latest_snapshot = await db.snapshots.find_one(
        {"patient_id": data.patient_id}, sort=[("timestamp", -1)]
    )
    
    current_meds = latest_snapshot["medications"] if latest_snapshot else []
    conflicts = detect_conflicts([Medication(**m) for m in current_meds], data.medications)
    
    new_snapshot = {
        "snapshot_id": str(uuid.uuid4()),
        "patient_id": data.patient_id,
        "source": data.source,
        "timestamp": datetime.utcnow(),
        "medications": [m.dict() for m in data.medications],
        "conflicts": conflicts,
        "resolved": False
    }
    
    await db.snapshots.insert_one(new_snapshot)
    return {"status": "success", "snapshot_id": new_snapshot["snapshot_id"], "conflicts_found": len(conflicts)}

@app.get("/reporting/high-conflict-clinics")
async def get_high_conflict_patients():
    # Aggregation: Count patients with unresolved conflicts
    pipeline = [
        {"$match": {"resolved": False, "conflicts": {"$not": {"$size": 0}}}},
        {"$group": {"_id": "$patient_id", "total_conflicts": {"$sum": 1}}},
        {"$match": {"total_conflicts": {"$gte": 1}}}
    ]
    results = await db.snapshots.aggregate(pipeline).to_list(length=100)
    return results