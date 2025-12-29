from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, DateTime, Text, LargeBinary
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="public") # public, authority
    is_active = Column(Boolean, default=True)
    
    reports = relationship("Report", back_populates="reporter")

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"))
    
    # Child details (some might be unknown)
    child_name = Column(String, nullable=True)
    age_audit = Column(String, nullable=True) # Estimated age range
    gender = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    
    # Media & Location
    image_url = Column(String, nullable=True) 
    location_lat = Column(Float)
    location_long = Column(Float)
    address = Column(String, nullable=True)
    
    # Meta
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="open") # open, verified, closed, match_found
    
    # AI 
    # Storing embedding as binary or JSON string. For MVP simple storage.
    embedding = Column(Text, nullable=True) 

    reporter = relationship("User", back_populates="reports")
