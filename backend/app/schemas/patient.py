"""
Pydantic schemas for patient data
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
from datetime import date, datetime

class PatientCreate(BaseModel):
    """Schema for creating a new patient"""
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    medical_history: Optional[str] = None
    
    # Clinical data for multi-modal AI
    smoking_status: Optional[str] = None  # 'current', 'former', 'never'
    pack_years: Optional[float] = None  # Pack-years (packs/day × years)
    years_since_quit: Optional[int] = None  # Years since quitting (if former smoker)
    symptoms: Optional[List[str]] = None  # ['cough', 'hemoptysis', 'weight_loss', 'chest_pain']
    family_history_lung_cancer: Optional[bool] = None
    genetic_markers: Optional[Dict[str, str]] = None

class PatientUpdate(BaseModel):
    """Schema for updating patient information"""
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    medical_history: Optional[str] = None
    
    # Clinical data for multi-modal AI
    smoking_status: Optional[str] = None
    pack_years: Optional[float] = None
    years_since_quit: Optional[int] = None
    symptoms: Optional[List[str]] = None
    family_history_lung_cancer: Optional[bool] = None
    genetic_markers: Optional[Dict[str, str]] = None

class PatientResponse(BaseModel):
    """Schema for patient response"""
    id: int
    user_id: int
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    medical_history: Optional[str] = None
    
    # Clinical data for multi-modal AI
    smoking_status: Optional[str] = None
    pack_years: Optional[float] = None
    years_since_quit: Optional[int] = None
    symptoms: Optional[List[str]] = None
    family_history_lung_cancer: Optional[bool] = None
    genetic_markers: Optional[Dict[str, str]] = None
    
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

