"""
CT Scan model for storing scan information and predictions
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class CTScan(Base):
    """CT Scan model for storing scan metadata and predictions"""
    
    __tablename__ = "ct_scans"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)  # Path to stored file
    file_size = Column(Integer, nullable=True)  # File size in bytes
    model_used = Column(String(100), nullable=True)  # Model name used for prediction
    prediction = Column(String(100), nullable=True)  # Predicted class (Normal, Adenocarcinoma, etc.)
    confidence = Column(Float, nullable=True)  # Confidence score (0-1)
    class_probabilities = Column(JSON, nullable=True)  # All class probabilities
    grad_cam_image_path = Column(String(500), nullable=True)  # Path to Grad-CAM visualization
    upload_time = Column(DateTime(timezone=True), server_default=func.now())
    analysis_time = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    patient = relationship("Patient", back_populates="ct_scans")
    user = relationship("User", back_populates="ct_scans")
    
    def __repr__(self):
        return f"<CTScan(id={self.id}, patient_id={self.patient_id}, prediction={self.prediction})>"

