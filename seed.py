import asyncio
import httpx
import random

async def seed_data():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # A list of drugs to randomize
        drugs = ["Lisinopril", "Metformin", "Atorvastatin", "Amlodipine", "Omeprazole"]
        dosages = ["10mg", "20mg", "40mg", "500mg", "1000mg"]
        sources = ["clinic_emr", "hospital_discharge", "patient_reported"]
        
        print("Starting seeding process for 20 patients...")

        for i in range(1, 21):
            patient_id = f"PATIENT_{i:03d}"
            
            # 1. First, create an initial record (Baseline)
            initial_payload = {
                "patient_id": patient_id,
                "source": "clinic_emr",
                "medications": [
                    {"name": random.choice(drugs), "dosage": random.choice(dosages), "status": "active"}
                ]
            }
            await client.post("/ingest", json=initial_payload)

            # 2. Create a second record to trigger a potential conflict
            # Some will have dosage conflicts, some will be 'stopped'
            conflict_type = random.choice(["dosage_mismatch", "stopped_conflict", "no_conflict"])
            
            if conflict_type == "dosage_mismatch":
                # Same drug from initial, but different dose
                med_name = initial_payload["medications"][0]["name"]
                new_dose = "5mg" if initial_payload["medications"][0]["dosage"] != "5mg" else "100mg"
                second_meds = [{"name": med_name, "dosage": new_dose, "status": "active"}]
            
            elif conflict_type == "stopped_conflict":
                # Same drug, but marked as stopped
                med_name = initial_payload["medications"][0]["name"]
                second_meds = [{"name": med_name, "dosage": initial_payload["medications"][0]["dosage"], "status": "stopped"}]
            
            else:
                # Totally different drug (no conflict)
                second_meds = [{"name": "Aspirin", "dosage": "81mg", "status": "active"}]

            second_payload = {
                "patient_id": patient_id,
                "source": random.choice(sources[1:]),
                "medications": second_meds
            }
            
            response = await client.post("/ingest", json=second_payload)
            result = response.json()
            print(f"Seeded {patient_id}: Conflicts found = {result.get('conflicts_found')}")

        print("\nSeeding complete! You now have a varied dataset.")

if __name__ == "__main__":
    asyncio.run(seed_data())