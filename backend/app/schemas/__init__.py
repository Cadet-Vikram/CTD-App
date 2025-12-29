from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime

# Token
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

# User
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    role: str = "public"

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

# Report
class ReportBase(BaseModel):
    child_name: Optional[str] = None
    age_audit: Optional[str] = None # e.g. "5-8"
    gender: Optional[str] = None
    description: Optional[str] = None
    location_lat: float
    location_long: float
    address: Optional[str] = None

class ReportCreate(ReportBase):
    pass
    # Image will be uploaded separately as Form data usually
    
class Report(ReportBase):
    id: int
    reporter_id: int
    image_url: Optional[str] = None
    status: str
    timestamp: datetime
    
    class Config:
        from_attributes = True
