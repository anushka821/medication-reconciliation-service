import pytest
from main import detect_conflicts, Medication

def test_dosage_mismatch_conflict():
    # Existing medication in the system
    current_meds = [Medication(name="Lisinopril", dosage="10mg", status="active")]
    
    # New incoming medication with a different dose
    new_meds = [Medication(name="Lisinopril", dosage="20mg", status="active")]
    
    conflicts = detect_conflicts(current_meds, new_meds)
    
    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "dosage_mismatch"

def test_stopped_medication_conflict():
    # Existing medication is active
    current_meds = [Medication(name="Metformin", dosage="500mg", status="active")]
    
    # New source explicitly says it is stopped
    new_meds = [Medication(name="Metformin", dosage="500mg", status="stopped")]
    
    conflicts = detect_conflicts(current_meds, new_meds)
    
    assert len(conflicts) == 1
    assert conflicts[0]["type"] == "status_conflict"

def test_no_conflict_scenario():
    current_meds = [Medication(name="Aspirin", dosage="81mg", status="active")]
    new_meds = [Medication(name="Aspirin", dosage="81mg", status="active")]
    
    conflicts = detect_conflicts(current_meds, new_meds)
    
    assert len(conflicts) == 0