"""
Reminders endpoint for sending SMS reminders to patients
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict
import logging

from app.core.database import get_db
from app.models.user import User
from app.api.v1.dependencies import get_current_user
from app.services.sms_service import get_sms_service
from app.services.high_risk_service import get_high_risk_service
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()


class SendReminderRequest(BaseModel):
    """Request to send a reminder"""
    patient_id: int
    message: Optional[str] = None  # Custom message, or None to use template
    reminder_type: str = "routine_screening"  # routine_screening, high_risk_followup, custom
    hospital_name: Optional[str] = None
    contact_phone: Optional[str] = None


class SendReminderResponse(BaseModel):
    """Response from sending reminder"""
    success: bool
    message: str
    sms_result: Optional[Dict] = None


class HighRiskPatientResponse(BaseModel):
    """Response with high-risk patient info"""
    patient_id: int
    patient_name: str
    phone: Optional[str]
    email: Optional[str]
    age: Optional[int]
    risk_factors: List[str]
    last_scan_date: Optional[str]
    last_scan_prediction: Optional[str]
    last_scan_confidence: Optional[float]
    months_since_last_scan: Optional[float]
    needs_reminder: bool
    reason: str


@router.get("/high-risk-patients", response_model=List[HighRiskPatientResponse])
async def get_high_risk_patients(
    months_since_last_scan: int = 6,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get list of high-risk patients who tested normal and need routine screening reminders
    
    Args:
        months_since_last_scan: Minimum months since last scan to include
        db: Database session
        current_user: Authenticated user
    
    Returns:
        List of high-risk patients needing reminders
    """
    try:
        high_risk_service = get_high_risk_service()
        patients = high_risk_service.get_high_risk_patients_with_normal_scans(
            db=db,
            user_id=current_user.id,
            months_since_last_scan=months_since_last_scan
        )
        
        return patients
    except Exception as e:
        logger.error(f"Error fetching high-risk patients: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch high-risk patients: {str(e)}"
        )


@router.post("/send", response_model=SendReminderResponse)
async def send_reminder(
    request: SendReminderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send SMS reminder to a patient
    
    Args:
        request: Reminder request with patient_id and optional custom message
        db: Database session
        current_user: Authenticated user
    
    Returns:
        Response with success status and SMS result
    """
    from app.models.patient import Patient
    from app.models.ct_scan import CTScan
    
    # Get patient
    patient = db.query(Patient).filter(
        Patient.id == request.patient_id,
        Patient.user_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    if not patient.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Patient does not have a phone number on file"
        )
    
    # Get last scan info
    last_scan = db.query(CTScan).filter(
        CTScan.patient_id == patient.id
    ).order_by(CTScan.upload_time.desc()).first()
    
    last_scan_date = None
    if last_scan:
        try:
            # Parse date for template
            scan_date = datetime.fromisoformat(last_scan.upload_time.replace('Z', '+00:00'))
            if scan_date.tzinfo:
                scan_date = scan_date.replace(tzinfo=None)
            last_scan_date = scan_date.strftime("%B %d, %Y")
        except:
            last_scan_date = last_scan.upload_time
    
    # Get SMS service
    sms_service = get_sms_service()
    
    if not sms_service.is_configured():
        # SMS not configured - return error
        return SendReminderResponse(
            success=False,
            message="SMS service is not configured. Please configure Twilio credentials.",
            sms_result={"error": "SMS service not configured"}
        )
    
    # Send SMS
    if request.message:
        # Custom message
        result = sms_service.send_sms(
            to_phone=patient.phone,
            message=request.message,
            patient_name=patient.name
        )
    else:
        # Use template
        result = sms_service.send_reminder(
            to_phone=patient.phone,
            patient_name=patient.name,
            reminder_type=request.reminder_type,
            hospital_name=request.hospital_name or "LungScan AI Medical Center",
            contact_phone=request.contact_phone or current_user.phone,
            last_screening_date=last_scan_date,
            months_until_next=6
        )
    
    if result.get("success"):
        logger.info(f"✅ Reminder sent to patient {patient.name} ({patient.phone}) by user {current_user.username}")
        return SendReminderResponse(
            success=True,
            message=f"Reminder sent successfully to {patient.name}",
            sms_result=result
        )
    else:
        logger.error(f"❌ Failed to send reminder to {patient.name}: {result.get('error')}")
        return SendReminderResponse(
            success=False,
            message=f"Failed to send reminder: {result.get('error', 'Unknown error')}",
            sms_result=result
        )


@router.post("/bulk", response_model=Dict)
async def send_bulk_reminders(
    patient_ids: List[int],
    reminder_type: str = "routine_screening",
    hospital_name: Optional[str] = None,
    contact_phone: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send bulk reminders to multiple patients
    
    Args:
        patient_ids: List of patient IDs to send reminders to
        reminder_type: Type of reminder template
        hospital_name: Hospital name for template
        contact_phone: Contact phone for template
        db: Database session
        current_user: Authenticated user
    
    Returns:
        Summary of sent reminders
    """
    from app.models.patient import Patient
    
    results = {
        "total": len(patient_ids),
        "successful": 0,
        "failed": 0,
        "details": []
    }
    
    sms_service = get_sms_service()
    
    if not sms_service.is_configured():
        return {
            "total": len(patient_ids),
            "successful": 0,
            "failed": len(patient_ids),
            "details": [{"patient_id": pid, "error": "SMS service not configured"} for pid in patient_ids],
            "error": "SMS service is not configured"
        }
    
    for patient_id in patient_ids:
        try:
            patient = db.query(Patient).filter(
                Patient.id == patient_id,
                Patient.user_id == current_user.id
            ).first()
            
            if not patient or not patient.phone:
                results["failed"] += 1
                results["details"].append({
                    "patient_id": patient_id,
                    "success": False,
                    "error": "Patient not found or no phone number"
                })
                continue
            
            # Send reminder
            result = sms_service.send_reminder(
                to_phone=patient.phone,
                patient_name=patient.name,
                reminder_type=reminder_type,
                hospital_name=hospital_name or "LungScan AI Medical Center",
                contact_phone=contact_phone or current_user.phone
            )
            
            if result.get("success"):
                results["successful"] += 1
                results["details"].append({
                    "patient_id": patient_id,
                    "patient_name": patient.name,
                    "success": True
                })
            else:
                results["failed"] += 1
                results["details"].append({
                    "patient_id": patient_id,
                    "patient_name": patient.name,
                    "success": False,
                    "error": result.get("error")
                })
        except Exception as e:
            results["failed"] += 1
            results["details"].append({
                "patient_id": patient_id,
                "success": False,
                "error": str(e)
            })
    
    logger.info(f"Bulk reminders sent: {results['successful']}/{results['total']} successful")
    return results

