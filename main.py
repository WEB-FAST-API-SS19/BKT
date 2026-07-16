from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from datetime import datetime
from database import engine, get_db
import models, schemas, crud

# Hàm tự động tạo bảng
def init_db():
    models.Base.metadata.create_all(bind=engine)

init_db()

app = FastAPI(title="TechRent Device Manager API")

# Hàm chuẩn hóa đầu ra 6 trường
def format_response(request: Request, status_code: int, data: any, message: str, error: str = None):
    return {
        "statusCode": status_code,
        "data": data,
        "message": message,
        "timestamp": datetime.now().isoformat(timespec='seconds'),
        "path": request.url.path,
        "error": error
    }

# Bắt lỗi Pydantic Validation (Lỗi 422) thành chuẩn Response 6 trường
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=format_response(request, 422, None, "Dữ liệu đầu vào không hợp lệ", str(exc.errors()))
    )

# Bắt lỗi HTTPException (404, 400, 409...) thành chuẩn Response 6 trường
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=format_response(request, exc.status_code, None, exc.detail, exc.detail)
    )

@app.get("/devices")
def read_devices(request: Request, category: str = None, status: str = None, sort_by: str = None, order: str = "asc", db: Session = Depends(get_db)):
    devices = crud.get_devices(db, category=category, status=status, sort_by=sort_by, order=order)
    return format_response(request, 200, devices, "Lấy danh sách thiết bị thành công")

@app.get("/devices/{device_id}")
def read_device(device_id: str, request: Request, db: Session = Depends(get_db)):
    db_device = crud.get_device(db, device_id=device_id)
    if db_device is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy mã thiết bị")
    return format_response(request, 200, db_device, "Lấy thông tin chi tiết thành công")

@app.post("/devices", status_code=201)
def create_device(device: schemas.DeviceCreate, request: Request, db: Session = Depends(get_db)):
    db_device = crud.get_device(db, device_id=device.id)
    if db_device:
        raise HTTPException(status_code=400, detail="Mã thiết bị đã tồn tại (Trùng khóa chính)")
    created_device = crud.create_device(db, device)
    return format_response(request, 201, created_device, "Thêm mới thiết bị thành công")

@app.put("/devices/{device_id}")
def update_device(device_id: str, device_update: schemas.DeviceUpdate, request: Request, db: Session = Depends(get_db)):
    db_device = crud.get_device(db, device_id=device_id)
    if db_device is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy thiết bị để cập nhật")
    updated_device = crud.update_device(db, db_device, device_update)
    return format_response(request, 200, updated_device, "Cập nhật thiết bị thành công")

@app.delete("/devices/{device_id}")
def delete_device(device_id: str, request: Request, db: Session = Depends(get_db)):
    db_device = crud.get_device(db, device_id=device_id)
    if db_device is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy thiết bị để xóa")
    crud.delete_device(db, db_device)
    return format_response(request, 200, None, "Xóa thiết bị thành công")