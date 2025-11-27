"""
Results endpoint for retrieving analysis results
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.user import User
from app.models.ct_scan import CTScan
from app.schemas.ct_scan import CTScanResponse
from app.api.v1.dependencies import get_current_user

router = APIRouter()

@router.get("", response_model=List[CTScanResponse])
async def get_user_scans(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all scans for the current user
    Returns list of CT scans with predictions for the logged-in user
    """
    scans = db.query(CTScan).filter(
        CTScan.user_id == current_user.id
    ).order_by(CTScan.upload_time.desc()).offset(skip).limit(limit).all()
    
    return scans

@router.get("/{patient_id}", response_model=List[CTScanResponse])
async def get_patient_results(
    patient_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all analysis results for a specific patient
    Returns list of CT scans with predictions
    """
    # Verify patient belongs to user
    from app.models.patient import Patient
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.user_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Get scans for patient
    scans = db.query(CTScan).filter(
        CTScan.patient_id == patient_id,
        CTScan.user_id == current_user.id
    ).order_by(CTScan.upload_time.desc()).offset(skip).limit(limit).all()
    
    return scans

@router.get("/scan/{scan_id}", response_model=CTScanResponse)
async def get_scan_result(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific scan result by ID
    """
    scan = db.query(CTScan).filter(
        CTScan.id == scan_id,
        CTScan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found"
        )
    
    return scan

