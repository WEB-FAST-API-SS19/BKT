from sqlalchemy.orm import Session
import models, schemas

def get_devices(db: Session, category: str = None, status: str = None, sort_by: str = None, order: str = "asc"):
    query = db.query(models.Device)
    
    # 1. Tìm kiếm (Lọc)
    if category:
        query = query.filter(models.Device.category.ilike(f"%{category}%"))
    if status:
        query = query.filter(models.Device.status == status)
        
    # 2. Sắp xếp động
    if sort_by == "rental_rate":
        query = query.order_by(models.Device.rental_rate.desc() if order == "desc" else models.Device.rental_rate.asc())
    elif sort_by == "release_year":
        query = query.order_by(models.Device.release_year.desc() if order == "desc" else models.Device.release_year.asc())
    else:
        query = query.order_by(models.Device.id.asc())
        
    return query.all()

def get_device(db: Session, device_id: str):
    return db.query(models.Device).filter(models.Device.id == device_id).first()

def create_device(db: Session, device: schemas.DeviceCreate):
    db_device = models.Device(**device.dict())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def update_device(db: Session, db_device: models.Device, device_update: schemas.DeviceUpdate):
    update_data = device_update.dict(exclude_unset=True) # Chỉ cập nhật trường có gửi lên
    for key, value in update_data.items():
        setattr(db_device, key, value)
    db.commit()
    db.refresh(db_device)
    return db_device

def delete_device(db: Session, db_device: models.Device):
    db.delete(db_device)
    db.commit()
    return db_device