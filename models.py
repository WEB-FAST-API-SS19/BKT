from sqlalchemy import Column, String, Float, Integer
from database import Base

class Device(Base):
    __tablename__ = "devices"

    id = Column(String(50), primary_key=True, index=True)
    category = Column(String(50), nullable=False)
    model = Column(String(100), nullable=False)
    rental_rate = Column(Float, nullable=False)
    release_year = Column(Integer, nullable=False)
    status = Column(String(20), default="available", nullable=False)