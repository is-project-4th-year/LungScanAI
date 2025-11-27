"""
Patient CRUD endpoints
Create, read, update, and delete patient records
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.user import User
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.api.v1.dependencies import get_current_user

router = APIRouter()

@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new patient record
    Only authenticated users can create patients
    """
    db_patient = Patient(
        user_id=current_user.id,
        name=patient_data.name,
        age=patient_data.age,
        gender=patient_data.gender,
        date_of_birth=patient_data.date_of_birth,
        email=patient_data.email,
        phone=patient_data.phone,
        medical_history=patient_data.medical_history,
        # Clinical data for multi-modal AI
        smoking_status=patient_data.smoking_status,
        pack_years=patient_data.pack_years,
        years_since_quit=patient_data.years_since_quit,
        symptoms=patient_data.symptoms,
        family_history_lung_cancer=patient_data.family_history_lung_cancer,
        genetic_markers=patient_data.genetic_markers
    )
    
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    
    return db_patient

@router.get("", response_model=List[PatientResponse])
async def get_patients(
    skip: int = 0,
    limit: int = 100,
    sort_by_risk: bool = True,  # Sort high-risk patients first
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all patients
    - Admins can see all patients in the system
    - Clinicians can see all patients (created by admins) to select for scan uploads
    - High-risk patients are prioritized/sorted first for clinician workflow
    
    Args:
        sort_by_risk: If True, sort high-risk patients first (default: True)
    
    Returns:
        List of all patients with pagination, sorted by risk level if requested
    """
    # All authenticated users (admins and clinicians) can see all patients
    # Admins create patients, and clinicians need to select them for uploads
    patients = db.query(Patient).all()
    
    # Sort by risk level (high-risk first) for clinician prioritization
    if sort_by_risk:
        from app.services.high_risk_service import get_high_risk_service
        high_risk_service = get_high_risk_service()
        
        # Calculate risk score for each patient and sort
        def calculate_risk_score(patient: Patient) -> tuple:
            """Calculate risk score for sorting: (is_high_risk, risk_score, name)"""
            is_high_risk, risk_factors = high_risk_service.is_high_risk_patient(patient)
            
            # Calculate numeric risk score for sorting
            risk_score = 0
            if patient.age and patient.age >= 55:
                risk_score += 1
            smoking_status = getattr(patient, 'smoking_status', None)
            pack_years = getattr(patient, 'pack_years', None)
            if smoking_status:
                if smoking_status.lower() == 'current':
                    risk_score += 2
                    if pack_years and pack_years >= 20:
                        risk_score += 1
                elif smoking_status.lower() == 'former':
                    risk_score += 1
                    if pack_years and pack_years >= 20:
                        risk_score += 1
            if getattr(patient, 'family_history_lung_cancer', None):
                risk_score += 1
            symptoms = getattr(patient, 'symptoms', None)
            if symptoms and isinstance(symptoms, list) and len(symptoms) > 0:
                risk_score += 1
            
            # Return tuple for sorting: (is_high_risk (False=0, True=1), risk_score, name)
            # High-risk patients (True) sort before low-risk (False)
            # Within same risk category, sort by risk_score (higher first)
            return (not is_high_risk, -risk_score, patient.name.lower())  # negate for descending
        
        # Sort: high-risk first (is_high_risk=True), then by risk_score descending
        patients = sorted(patients, key=calculate_risk_score)
    
    # Apply pagination after sorting
    patients = patients[skip:skip + limit]
    
    return patients

@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific patient by ID
    Users can only access their own patients
    """
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.user_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    return patient

@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: int,
    patient_data: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a patient record
    Users can only update their own patients
    """
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.user_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Update only provided fields
    update_data = patient_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)
    
    db.commit()
    db.refresh(patient)
    
    return patient

@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a patient record
    Users can only delete their own patients
    """
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.user_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    db.delete(patient)
    db.commit()
    
    return None

