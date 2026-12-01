from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.base import Base


class RecipientProfile(Base):
    __tablename__ = "recipient_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    city = Column(String(100), nullable=False)
    locality = Column(String(100), nullable=False)
    pin_code = Column(String(10), nullable=False)