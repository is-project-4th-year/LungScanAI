"""
Patient model for storing patient information
"""

from sqlalchemy import Column, Integer, String, Date, Text, DateTime, ForeignKey, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Patient(Base):
    """Patient model for storing patient details"""
    
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=True)
    gender = Column(String(10), nullable=True)  # M, F, Other
    date_of_birth = Column(Date, nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    medical_history = Column(Text, nullable=True)
    
    # Clinical data for multi-modal AI
    smoking_status = Column(String(20), nullable=True)  # 'current', 'former', 'never'
    pack_years = Column(Float, nullable=True)  # Pack-years (packs/day × years)
    years_since_quit = Column(Integer, nullable=True)  # Years since quitting (if former smoker)
    symptoms = Column(JSON, nullable=True)  # List of symptoms: ['cough', 'hemoptysis', 'weight_loss', 'chest_pain']
    family_history_lung_cancer = Column(Boolean, nullable=True)  # Family history of lung cancer
    genetic_markers = Column(JSON, nullable=True)  # Optional: {'EGFR': 'mutation', 'KRAS': 'wild_type'}
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="patients")
    ct_scans = relationship("CTScan", back_populates="patient", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Patient(id={self.id}, name={self.name}, user_id={self.user_id})>"

