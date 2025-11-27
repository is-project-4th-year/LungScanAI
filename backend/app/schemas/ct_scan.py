"""
Pydantic schemas for CT scan data and analysis
"""

import warnings
# Suppress Pydantic warnings about protected namespaces - we're handling it with ConfigDict
warnings.filterwarnings('ignore', message='.*protected namespace.*', category=UserWarning)

from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime

class CTScanUpload(BaseModel):
    """Schema for CT scan upload metadata"""
    model_config = ConfigDict(protected_namespaces=())  # Allow fields starting with 'model_'
    
    patient_id: int
    model_used: Optional[str] = None

class CTScanResponse(BaseModel):
    """Schema for CT scan response"""
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # Allow fields starting with 'model_'
    )
    
    id: int
    patient_id: int
    user_id: int
    filename: str
    file_path: str
    file_size: Optional[int] = None
    model_used: Optional[str] = None
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    class_probabilities: Optional[Dict[str, float]] = None
    upload_time: datetime
    analysis_time: Optional[datetime] = None
    grad_cam_image_path: Optional[str] = None

class AnalysisRequest(BaseModel):
    """Schema for analysis request"""
    model_config = ConfigDict(protected_namespaces=())  # Allow fields starting with 'model_'
    
    scan_id: int
    model_name: Optional[str] = None
    generate_gradcam: bool = True  # Whether to generate Grad-CAM visualization

class AnalysisResponse(BaseModel):
    """Schema for analysis response"""
    model_config = ConfigDict(protected_namespaces=())  # Allow fields starting with 'model_'
    
    status: str
    message: str
    scan_id: int
    prediction: str
    confidence: float
    class_probabilities: Dict[str, float]
    model_used: str
    analysis_time: datetime
    grad_cam_image_path: Optional[str] = None  # Path to Grad-CAM visualization

