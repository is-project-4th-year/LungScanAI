"""
File upload endpoint for CT scans
Handles file uploads and stores metadata in database
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Tuple, Optional
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.patient import Patient
from app.models.ct_scan import CTScan
from app.schemas.ct_scan import CTScanResponse
from app.api.v1.dependencies import get_current_user
from datetime import datetime
import os
import uuid
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

def validate_file(file: UploadFile, max_size: int = None) -> Tuple[bool, Optional[str]]:
    """
    Validate uploaded file extension and size
    Returns: (is_valid, error_message)
    """
    if not file.filename:
        return False, "Filename is required"
    
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        allowed_str = ", ".join(settings.ALLOWED_EXTENSIONS)
        return False, f"Invalid file type '{file_ext}'. Allowed types: {allowed_str}"
    
    # Check file size if max_size is provided
    if max_size and hasattr(file, 'size') and file.size:
        if file.size > max_size:
            size_mb = max_size / (1024 * 1024)
            return False, f"File size exceeds maximum allowed size of {size_mb:.1f}MB"
    
    return True, None

def save_uploaded_file(file: UploadFile, upload_dir: str) -> Tuple[str, int]:
    """
    Save uploaded file to disk
    Returns: (file_path, file_size)
    """
    # Generate unique filename
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Ensure upload directory exists
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save file
    file_size = 0
    with open(file_path, "wb") as buffer:
        content = file.file.read()
        buffer.write(content)
        file_size = len(content)
    
    return file_path, file_size

@router.post("", response_model=CTScanResponse, status_code=status.HTTP_201_CREATED)
async def upload_scan(
    file: UploadFile = File(...),
    patient_id: int = Form(None),
    model_used: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a CT scan file
    Accepts image files (PNG, JPEG) or DICOM files
    Stores file and metadata in database
    
    If patient_id is not provided, automatically creates a patient record
    for the current user using their name and email.
    """
    # Handle patient selection/creation
    patient = None
    
    if patient_id:
        # Admin or user with existing patient - validate it belongs to user
        patient = db.query(Patient).filter(
            Patient.id == patient_id,
            Patient.user_id == current_user.id
        ).first()
        
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found"
            )
    else:
        # Regular user - auto-create or use existing patient
        # Check if user already has a patient record
        patient = db.query(Patient).filter(
            Patient.user_id == current_user.id
        ).first()
        
        # If no patient exists, create one automatically
        if not patient:
            patient_name = f"{current_user.first_name} {current_user.last_name}"
            patient = Patient(
                user_id=current_user.id,
                name=patient_name,
                email=current_user.email,
                phone=current_user.phone
            )
            db.add(patient)
            db.commit()
            db.refresh(patient)
    
    # Validate file
    is_valid, error_msg = validate_file(file, max_size=settings.MAX_UPLOAD_SIZE)
    if not is_valid:
        logger.warning(f"File validation failed: {error_msg} (user: {current_user.username})")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg or "File validation failed"
        )
    
    try:
        # Save file
        file_path, file_size = save_uploaded_file(file, settings.UPLOAD_DIR)
        
        # Verify file size after saving
        if file_size > settings.MAX_UPLOAD_SIZE:
            # Clean up the saved file
            try:
                os.remove(file_path)
            except:
                pass
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size ({file_size / (1024*1024):.1f}MB) exceeds maximum allowed size ({settings.MAX_UPLOAD_SIZE / (1024*1024):.1f}MB)"
            )
        
        # Create database record
        db_scan = CTScan(
            patient_id=patient.id,  # Use the patient (either selected or auto-created)
            user_id=current_user.id,
            filename=file.filename,
            file_path=file_path,
            file_size=file_size,
            model_used=model_used
        )
        
        db.add(db_scan)
        db.commit()
        db.refresh(db_scan)
        
        return db_scan
    
    except HTTPException:
        # Re-raise HTTP exceptions (e.g., validation errors)
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while uploading the file. Please try again or contact support if the problem persists."
        )

