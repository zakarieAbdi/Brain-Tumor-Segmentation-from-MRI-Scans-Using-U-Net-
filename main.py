import os
import io
import base64
import json
import numpy as np
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from PIL import Image
import pydicom
from sqlalchemy.orm import Session

from core.prediction import run_inference
from core.report_generator import generate_pdf_report
from core.database import get_db, User, Patient, ScanRecord
from core.auth import get_password_hash, verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from core.db import get_stats as db_get_stats, get_recent_history, add_prediction
from datetime import timedelta

app = FastAPI(title="NeuroSeg AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def image_to_base64(img: Image.Image) -> str:
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")

# --- AUTHENTICATION ---
@app.post("/api/register")
def register(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(password)
    new_user = User(username=username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully"}

@app.post("/api/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- PATIENTS ---
@app.get("/api/patients")
def get_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).all()
    return [{"id": p.id, "first_name": p.first_name, "last_name": p.last_name, "dob": p.date_of_birth, "gender": p.gender} for p in patients]

@app.post("/api/patients")
def create_patient(first_name: str = Form(...), last_name: str = Form(...), dob: str = Form(...), gender: str = Form(...), db: Session = Depends(get_db)):
    new_patient = Patient(first_name=first_name, last_name=last_name, date_of_birth=dob, gender=gender)
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return {"id": new_patient.id, "message": "Patient created successfully"}

# --- PREDICTIONS & STATS ---
@app.post("/api/predict")
async def predict(
    file: UploadFile = File(...),
    threshold: float = Form(0.5),
    epochs: int = Form(100),
    modality: str = Form("T2"),
    patient_id: int = Form(None),
    db: Session = Depends(get_db)
):
    try:
        contents = await file.read()
        
        # DICOM Support
        if file.filename.lower().endswith(".dcm"):
            ds = pydicom.dcmread(io.BytesIO(contents))
            arr = ds.pixel_array.astype(float)
            arr = arr - np.min(arr)
            arr = arr / np.max(arr)
            arr = (arr * 255).astype(np.uint8)
            image = Image.fromarray(arr).convert("RGB")
        else:
            image = Image.open(io.BytesIO(contents))
            if file.filename.lower().endswith((".tif", ".tiff")):
                if image.mode in ("I;16", "I;16B", "I;16L", "I", "F", "RGBA"):
                    arr = np.array(image, dtype=float)
                    arr = arr - np.min(arr)
                    max_val = np.max(arr)
                    if max_val > 0:
                        arr = arr / max_val
                    arr = (arr * 255).astype(np.uint8)
                    image = Image.fromarray(arr).convert("RGB")
                else:
                    image = image.convert("RGB")
        
        model_filename = f"best_unet_lgg_{epochs}epochs.pth"
        model_path = os.path.join("models", model_filename)
        if not os.path.exists(model_path):
            model_path = os.path.join("models", "best_unet_lgg_100epochs.pth")
        
        results = run_inference(image, model_path, threshold=threshold, modality=modality)
        
        is_detected = bool(results["is_detected"])
        tumor_percentage = float(results["tumor_percentage"])
        tumor_pixels = int(results["tumor_pixels"])
        brain_pixels = int(results["brain_pixels"])
        tumor_severity = results["tumor_severity"]
        confidence = float(results["confidence"])
        
        # Ensure a default patient if none provided
        if not patient_id:
            default_patient = db.query(Patient).first()
            if not default_patient:
                default_patient = Patient(first_name="Anonymous", last_name="Patient", date_of_birth="Unknown", gender="Unknown")
                db.add(default_patient)
                db.commit()
                db.refresh(default_patient)
            patient_id = default_patient.id

        case_id = add_prediction(
            db=db,
            patient_id=patient_id,
            user_id=None,
            is_detected=is_detected,
            tumor_percentage=tumor_percentage,
            tumor_pixels=tumor_pixels,
            brain_pixels=brain_pixels,
            tumor_severity=tumor_severity,
            confidence=confidence
        )
        
        return {
            "status": "success",
            "is_detected": is_detected,
            "tumor_pixels": tumor_pixels,
            "brain_pixels": brain_pixels,
            "tumor_percentage": tumor_percentage,
            "tumor_severity": tumor_severity,
            "confidence": confidence,
            "images": {
                "original": image_to_base64(image.convert("RGB").resize((256, 256))),
                "mask": image_to_base64(results["mask"]),
                "overlay": image_to_base64(results["overlay"])
            },
            "epochs": int(epochs),
            "modality": modality,
            "case_id": case_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/preview")
async def preview_image(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        filename_lower = file.filename.lower()
        
        if filename_lower.endswith(".dcm"):
            ds = pydicom.dcmread(io.BytesIO(contents))
            arr = ds.pixel_array.astype(float)
            arr = arr - np.min(arr)
            arr = arr / np.max(arr)
            arr = (arr * 255).astype(np.uint8)
            img = Image.fromarray(arr).convert("RGB")
        else:
            img = Image.open(io.BytesIO(contents))
            if filename_lower.endswith((".tif", ".tiff")):
                if img.mode in ("I;16", "I;16B", "I;16L", "I", "F", "RGBA"):
                    arr = np.array(img, dtype=float)
                    arr = arr - np.min(arr)
                    max_val = np.max(arr)
                    if max_val > 0:
                        arr = arr / max_val
                    arr = (arr * 255).astype(np.uint8)
                    img = Image.fromarray(arr).convert("RGB")
                else:
                    img = img.convert("RGB")
            else:
                img = img.convert("RGB")
                
        buffered = io.BytesIO()
        img.resize((256, 256)).save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        return {"preview": img_str}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/report")
async def generate_report(
    case_id: str = Form(...),
    original_b64: str = Form(...),
    mask_b64: str = Form(...),
    overlay_b64: str = Form(...),
    tumor_pct: float = Form(...),
    tumor_pixels: int = Form(...),
    brain_pixels: int = Form(...),
    tumor_severity: str = Form(...),
    confidence: float = Form(...),
    interpretation: str = Form(...),
    processing_time: float = Form(...),
    alpha: float = Form(0.5),
    patient_id: int = Form(None),
    db: Session = Depends(get_db)
):
    try:
        orig_bytes = base64.b64decode(original_b64)
        mask_bytes = base64.b64decode(mask_b64)
        overlay_bytes = base64.b64decode(overlay_b64)
        
        orig_img = Image.open(io.BytesIO(orig_bytes))
        mask_img = Image.open(io.BytesIO(mask_bytes))
        overlay_img = Image.open(io.BytesIO(overlay_bytes))
        
        # Resolve patient details
        patient_name = "N/A"
        patient_dob = "N/A"
        patient_gender = "N/A"
        
        record = db.query(ScanRecord).filter(ScanRecord.case_id == case_id).first()
        patient = None
        if record:
            patient = db.query(Patient).filter(Patient.id == record.patient_id).first()
            
        if not patient and patient_id:
            patient = db.query(Patient).filter(Patient.id == patient_id).first()
            
        if patient:
            patient_name = f"{patient.first_name} {patient.last_name}"
            patient_dob = patient.date_of_birth
            patient_gender = patient.gender
            
        pdf_path = generate_pdf_report(
            case_id=case_id,
            original_img=orig_img,
            mask_img=mask_img,
            overlay_img=overlay_img,
            tumor_area_pct=tumor_pct,
            tumor_pixels=tumor_pixels,
            brain_pixels=brain_pixels,
            tumor_severity=tumor_severity,
            confidence=confidence,
            interpretation=interpretation,
            processing_time=processing_time,
            patient_name=patient_name,
            patient_dob=patient_dob,
            patient_gender=patient_gender,
            alpha=alpha
        )
        return FileResponse(pdf_path, filename=f"Report_{case_id}.pdf", media_type="application/pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    return db_get_stats(db)

@app.get("/api/history")
async def get_history(limit: int = 10, db: Session = Depends(get_db)):
    history = get_recent_history(db, limit=limit)
    return {"history": history}

# Mount static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
