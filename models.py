from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Clinic(Base):
    __tablename__ = "clinics"

    id = Column(Integer, primary_key=True, index=True)
    clinic_name = Column(String(100), nullable=False)
    specialty = Column(String(100), nullable=False)

    # Quan hệ 1-N với Doctor
    doctors = relationship("Doctor", back_populates="clinic")

class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    doctor_code = Column(String(20), nullable=False, unique=True)
    salary = Column(Float, nullable=False)
    clinic_id = Column(Integer, ForeignKey("clinics.id"))

    # N-1 với Clinic
    clinic = relationship("Clinic", back_populates="doctors")
    
    # 1-1 với License (Bắt buộc uselist=False ở đây)
    license = relationship("License", back_populates="doctor", uselist=False)

class License(Base):
    __tablename__ = "licenses"

    id = Column(Integer, primary_key=True, index=True)
    license_number = Column(String(30), nullable=False, unique=True)
    issue_by = Column(String(100), nullable=False)
    
    # UNIQUE để đảm bảo 1-1 dưới database
    doctor_id = Column(Integer, ForeignKey("doctors.id"), unique=True)

    # 1-1 với Doctor
    doctor = relationship("Doctor", back_populates="license")