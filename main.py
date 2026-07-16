import math
from fastapi import FastAPI, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, List

from database import engine, Base, get_db
import models
import schemas
import service

# Tự động tạo bảng (chỉ dùng cho môi trường dev/thực hành)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Clinic Management API")

# --- YÊU CẦU 2: GLOBAL EXCEPTION HANDLER ---
@app.exception_handler(IntegrityError)
async def integrity_error_handler(request, exc: IntegrityError):
    return JSONResponse(
        status_code=400,
        content={"detail": f"Lỗi toàn vẹn dữ liệu: Có thể do trùng lặp mã hoặc khóa ngoại không hợp lệ. ({str(exc.orig)})"}
    )

# --- CLINIC ENDPOINTS ---

@app.post("/clinics", response_model=schemas.ClinicResponse, status_code=status.HTTP_201_CREATED)
def create_clinic_endpoint(clinic: schemas.ClinicCreate, db: Session = Depends(get_db)):
    return service.create_clinic(db, clinic)

@app.get("/clinics", response_model=schemas.PaginatedClinicResponse)
def get_clinics(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Clinic)
    if search:
        query = query.filter(models.Clinic.clinic_name.ilike(f"%{search}%"))
        
    total_records = query.count()
    total_pages = math.ceil(total_records / limit)
    offset = (page - 1) * limit
    
    clinics = query.offset(offset).limit(limit).all()
    
    return {
        "total_records": total_records,
        "total_pages": total_pages,
        "current_page": page,
        "data": clinics
    }

@app.get("/clinics/{clinic_id}", response_model=schemas.ClinicDetailResponse)
def get_clinic_detail(clinic_id: int, db: Session = Depends(get_db)):
    clinic = service.get_clinic_by_id(db, clinic_id)
    if not clinic:
        raise HTTPException(status_code=404, detail="Không tìm thấy phòng khám")
    return clinic

# --- DOCTOR ENDPOINTS ---

@app.post("/doctors", response_model=schemas.DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor_endpoint(doctor: schemas.DoctorCreate, db: Session = Depends(get_db)):
    # Có thể check trước clinic_id nếu muốn trả về 400 rõ ràng hơn (dù IntegrityError đã cover)
    clinic = service.get_clinic_by_id(db, doctor.clinic_id)
    if not clinic:
         raise HTTPException(status_code=400, detail="clinic_id không tồn tại")
    
    # Validation doctor_code trùng lặp được xử lý tự động qua IntegrityError Handler
    return service.create_doctor(db, doctor)

@app.get("/doctors", response_model=List[schemas.DoctorResponse])
def get_doctors_by_clinic(clinic_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(models.Doctor)
    if clinic_id:
        query = query.filter(models.Doctor.clinic_id == clinic_id)
    return query.all()

@app.get("/doctors/{doctor_id}", response_model=schemas.DoctorResponse)
def get_doctor_detail(doctor_id: int, db: Session = Depends(get_db)):
    doctor = service.get_doctor_by_id(db, doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Không tìm thấy bác sĩ")
    return doctor

@app.patch("/doctors/{doctor_id}", response_model=schemas.DoctorResponse)
def update_doctor_endpoint(doctor_id: int, doctor_update: schemas.DoctorUpdate, db: Session = Depends(get_db)):
    updated_doctor = service.update_doctor(db, doctor_id, doctor_update)
    if not updated_doctor:
        raise HTTPException(status_code=404, detail="Không tìm thấy bác sĩ để cập nhật")
    return updated_doctor

# --- LICENSE ENDPOINTS ---

@app.delete("/licenses/{license_id}", status_code=status.HTTP_200_OK)
def delete_license_endpoint(license_id: int, db: Session = Depends(get_db)):
    success = service.delete_license(db, license_id)
    if not success:
        raise HTTPException(status_code=404, detail="Không tìm thấy chứng chỉ hành nghề")
    return {"message": "Deleted"}