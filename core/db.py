from sqlalchemy.orm import Session
from core.database import User, Patient, ScanRecord
from datetime import datetime

def get_stats(db: Session):
    total_scans = db.query(ScanRecord).count()
    tumors_detected = db.query(ScanRecord).filter(ScanRecord.is_detected == True).count()
    healthy_scans = db.query(ScanRecord).filter(ScanRecord.is_detected == False).count()
    
    return {
        "total_scans": total_scans,
        "tumors_detected": tumors_detected,
        "healthy_scans": healthy_scans
    }

def get_recent_history(db: Session, limit: int = 10):
    query = db.query(ScanRecord).order_by(ScanRecord.timestamp.desc())
    if limit and limit > 0:
        query = query.limit(limit)
    records = query.all()
    history = []
    for r in records:
        # Resolve patient name if patient exists
        patient_name = "Anonymous Patient"
        if r.patient:
            patient_name = f"{r.patient.first_name} {r.patient.last_name}"
            
        history.append({
            "case_id": r.case_id,
            "timestamp": r.timestamp.strftime("%b %d, %Y %H:%M"),
            "diagnosis": "Tumor Detected" if r.is_detected else "Healthy",
            "tumor_area": f"{r.tumor_percentage:.1f}%" if r.is_detected else "0%",
            "patient_name": patient_name
        })
    return history

def add_prediction(db: Session, patient_id: int, user_id: int, is_detected: bool, tumor_percentage: float, tumor_pixels: int, brain_pixels: int, tumor_severity: str, confidence: float):
    # Generate Case ID
    total_scans = db.query(ScanRecord).count()
    case_id = f"NS-{1001 + total_scans}"
    
    new_record = ScanRecord(
        case_id=case_id,
        patient_id=patient_id,
        user_id=user_id,
        is_detected=is_detected,
        tumor_percentage=tumor_percentage,
        tumor_pixels=tumor_pixels,
        brain_pixels=brain_pixels,
        tumor_severity=tumor_severity,
        confidence=confidence
    )
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    return case_id
