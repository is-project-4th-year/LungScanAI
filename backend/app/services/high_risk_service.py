"""
High-Risk Patient Identification Service
Identifies patients who are high-risk and may need routine screening reminders
"""

import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.patient import Patient
from app.models.ct_scan import CTScan

logger = logging.getLogger(__name__)


class HighRiskPatientService:
    """Service for identifying high-risk patients who need routine screening"""
    
    def is_high_risk_patient(self, patient: Patient) -> Tuple[bool, List[str]]:
        """
        Determine if a patient is high-risk based on clinical data
        
        Args:
            patient: Patient object with clinical data
        
        Returns:
            Tuple of (is_high_risk: bool, risk_factors: List[str])
        """
        risk_factors = []
        risk_score = 0
        
        # Age >= 55
        if patient.age and patient.age >= 55:
            risk_factors.append(f"Age {patient.age} (≥55)")
            risk_score += 1
        
        # Current or former smoker
        smoking_status = getattr(patient, 'smoking_status', None)
        pack_years = getattr(patient, 'pack_years', None)
        
        if smoking_status:
            if smoking_status.lower() == 'current':
                risk_factors.append("Current smoker")
                risk_score += 2
                if pack_years and pack_years >= 20:
                    risk_factors.append(f"High pack-years ({pack_years})")
                    risk_score += 1
            elif smoking_status.lower() == 'former':
                risk_factors.append("Former smoker")
                risk_score += 1
                if pack_years and pack_years >= 20:
                    risk_factors.append(f"High pack-years ({pack_years})")
                    risk_score += 1
        
        # Family history of lung cancer
        family_history = getattr(patient, 'family_history_lung_cancer', None)
        if family_history:
            risk_factors.append("Family history of lung cancer")
            risk_score += 1
        
        # Symptoms present
        symptoms = getattr(patient, 'symptoms', None)
        if symptoms:
            if isinstance(symptoms, list) and len(symptoms) > 0:
                symptom_list = ", ".join(symptoms)
                risk_factors.append(f"Symptoms: {symptom_list}")
                risk_score += 1
        
        # Consider high-risk if score >= 2
        is_high_risk = risk_score >= 2
        
        return is_high_risk, risk_factors
    
    def get_high_risk_patients_with_normal_scans(
        self,
        db: Session,
        user_id: Optional[int] = None,
        months_since_last_scan: int = 6
    ) -> List[Dict]:
        """
        Get high-risk patients who had normal scan results and may need routine screening
        
        Args:
            db: Database session
            user_id: Optional user ID to filter by
            months_since_last_scan: Months since last scan to consider for reminder
        
        Returns:
            List of dictionaries with patient info and last scan details
        """
        # Get all patients (or filtered by user_id)
        query = db.query(Patient)
        if user_id:
            query = query.filter(Patient.user_id == user_id)
        
        patients = query.all()
        
        high_risk_patients = []
        cutoff_date = datetime.now() - timedelta(days=months_since_last_scan * 30)
        
        for patient in patients:
            # Check if patient is high-risk
            is_high_risk, risk_factors = self.is_high_risk_patient(patient)
            
            if not is_high_risk:
                continue
            
            # Get patient's scans (most recent first)
            scans_query = db.query(CTScan).filter(
                CTScan.patient_id == patient.id
            ).order_by(CTScan.upload_time.desc())
            
            if user_id:
                scans_query = scans_query.filter(CTScan.user_id == user_id)
            
            scans = scans_query.all()
            
            if not scans:
                # No scans yet - still include if high-risk
                high_risk_patients.append({
                    "patient_id": patient.id,
                    "patient_name": patient.name,
                    "phone": patient.phone,
                    "email": patient.email,
                    "age": patient.age,
                    "risk_factors": risk_factors,
                    "last_scan_date": None,
                    "last_scan_prediction": None,
                    "last_scan_confidence": None,
                    "months_since_last_scan": None,
                    "needs_reminder": True,
                    "reason": "High-risk patient, no scans yet"
                })
                continue
            
            # Get most recent scan
            last_scan = scans[0]
            last_scan_date = datetime.fromisoformat(last_scan.upload_time.replace('Z', '+00:00'))
            if last_scan_date.tzinfo:
                last_scan_date = last_scan_date.replace(tzinfo=None)
            
            months_ago = (datetime.now() - last_scan_date).days / 30
            
            # Check if last scan was normal
            prediction_lower = (last_scan.prediction or "").lower()
            is_normal = prediction_lower in ['normal', 'benign']
            
            # Include if:
            # 1. Last scan was normal AND more than X months ago
            # 2. OR last scan was more than 12 months ago regardless
            needs_reminder = False
            reason = ""
            
            if is_normal:
                if months_ago >= months_since_last_scan:
                    needs_reminder = True
                    reason = f"Normal scan {months_ago:.1f} months ago - routine screening recommended"
            elif months_ago >= 12:
                needs_reminder = True
                reason = f"Last scan was {months_ago:.1f} months ago - follow-up recommended"
            
            if needs_reminder:
                high_risk_patients.append({
                    "patient_id": patient.id,
                    "patient_name": patient.name,
                    "phone": patient.phone,
                    "email": patient.email,
                    "age": patient.age,
                    "risk_factors": risk_factors,
                    "last_scan_date": last_scan.upload_time,
                    "last_scan_prediction": last_scan.prediction,
                    "last_scan_confidence": last_scan.confidence,
                    "months_since_last_scan": round(months_ago, 1),
                    "needs_reminder": True,
                    "reason": reason
                })
        
        # Sort by months since last scan (most urgent first)
        high_risk_patients.sort(
            key=lambda x: x["months_since_last_scan"] or 999,
            reverse=True
        )
        
        logger.info(f"Found {len(high_risk_patients)} high-risk patients needing reminders")
        return high_risk_patients


# Global instance
_high_risk_service: Optional[HighRiskPatientService] = None

def get_high_risk_service() -> HighRiskPatientService:
    """Get or create high-risk service instance"""
    global _high_risk_service
    if _high_risk_service is None:
        _high_risk_service = HighRiskPatientService()
    return _high_risk_service

