from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey
from app.database.base import Base



class DonorProfile(Base):
    __tablename__ = "donor_profiles"


    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    blood_group = Column(String(5), nullable=False)
    age = Column(Integer, nullable=False)
    city = Column(String(100), nullable=False)
    locality = Column(String(100), nullable=False)
    pin_code = Column(String(10), nullable=False)
    last_donation_date = Column(Date, nullable=True)
    is_available = Column(Boolean, default=False, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

