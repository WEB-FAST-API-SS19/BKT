from pydantic import BaseModel, Field, validator
from typing import Optional

class DeviceBase(BaseModel):
    category: str = Field(..., min_length=2, max_length=50, description="Phân loại thiết bị")
    model: str = Field(..., min_length=1, description="Tên mẫu máy")
    rental_rate: float = Field(..., gt=0, description="Giá cho thuê (lớn hơn 0)")
    release_year: int = Field(..., ge=2018, le=2026, description="Năm ra mắt (2018-2026)")
    status: str = Field(default="available", description="Trạng thái máy")

    @validator('status')
    def check_status(cls, v):
        if v not in ["available", "rented", "repairing"]:
            raise ValueError('Trạng thái chỉ nhận: "available", "rented", "repairing"')
        return v

class DeviceCreate(DeviceBase):
    id: str = Field(..., description="Mã định danh thiết bị (Viết hoa)")

    @validator('id')
    def check_id_uppercase(cls, v):
        if not v.isupper():
            raise ValueError('Mã thiết bị bắt buộc phải viết hoa')
        return v

class DeviceUpdate(BaseModel):
    category: Optional[str] = Field(None, min_length=2, max_length=50)
    model: Optional[str] = Field(None, min_length=1)
    rental_rate: Optional[float] = Field(None, gt=0)
    release_year: Optional[int] = Field(None, ge=2018, le=2026)
    status: Optional[str] = None

    @validator('status')
    def check_status(cls, v):
        if v is not None and v not in ["available", "rented", "repairing"]:
            raise ValueError('Trạng thái chỉ nhận: "available", "rented", "repairing"')
        return v

class Device(DeviceCreate):
    class Config:
        orm_mode = True