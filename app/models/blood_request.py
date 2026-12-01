from sqlalchemy import Column, Integer, String, ForeignKey, Date, Text, DateTime, func
from app.database.base import Base


class BloodRequest(Base):
    __tablename__ = "blood_requests"

    id = Column(Integer, primary_key=True, index=True)
    recipient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    blood_group = Column(String(5), nullable=False)
    units_required = Column(Integer, nullable=False)
    hospital_name = Column(String(150), nullable=False)
    location = Column(String(150), nullable=False)
    required_date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(20), default="Open", nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)