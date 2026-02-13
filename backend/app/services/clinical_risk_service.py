"""
Clinical Risk Service
Calculates clinical risk adjustments based on patient clinical data for multi-modal AI
Combines CT scan imaging predictions with patient clinical risk factors
"""

import numpy as np
from typing import Dict, Optional, List
from app.models.patient import Patient
from app.services.ensemble_model_service import CLASS_LABELS
import logging

logger = logging.getLogger(__name__)


class ClinicalRiskService:
    """Service for calculating clinical risk adjustments to enhance image-based predictions"""
    
    def calculate_risk_multipliers(
        self,
        age: Optional[int] = None,
        smoking_status: Optional[str] = None,
        pack_years: Optional[float] = None,
        years_since_quit: Optional[int] = None,
        gender: Optional[str] = None,
        symptoms: Optional[List[str]] = None,
        family_history: Optional[bool] = None
    ) -> Dict[str, float]:
        """
        Calculate risk multipliers for each cancer type based on clinical factors
        
        These multipliers adjust image-based predictions to incorporate clinical risk.
        Higher multipliers increase the probability of cancer classes, lower multipliers
        increase the probability of normal class.
        
        Args:
            age: Patient age in years
            smoking_status: 'current', 'former', or 'never'
            pack_years: Pack-years calculation (packs/day × years)
            years_since_quit: Years since quitting (if former smoker)
            gender: 'M', 'F', or 'Other'
            symptoms: List of symptoms ['cough', 'hemoptysis', 'weight_loss', 'chest_pain']
            family_history: True if family history of lung cancer
        
        Returns:
            Dictionary mapping class names to risk multipliers
            Example: {'normal': 0.8, 'adenocarcinoma': 1.2, ...}
        """
        # Default multipliers (no adjustment)
        multipliers = {
            'normal': 1.0,
            'adenocarcinoma': 1.0,
            'squamous.cell.carcinoma': 1.0,
            'large.cell.carcinoma': 1.0
        }
        
        total_risk_factor = 1.0
        
        # Age factor (risk increases with age, peaks around 70)
        if age:
            if age >= 50:
                # Risk increases with age above 50
                age_factor = 1.0 + min(((age - 50) / 50) * 0.3, 0.3)  # Max +30% at age 100
            elif age < 40:
                # Lower risk for younger patients
                age_factor = 0.8  # -20% risk
            else:
                age_factor = 1.0
            total_risk_factor *= age_factor
            logger.debug(f"Age {age}: risk factor = {age_factor:.2f}")
        
        # Smoking factor (strongest predictor of lung cancer)
        if smoking_status:
            if smoking_status.lower() == 'current' and pack_years:
                # Current smokers: risk based on pack-years
                smoking_factor = 1.0 + min((pack_years / 40) * 0.5, 0.5)  # Up to +50%
                # Squamous cell carcinoma is strongly associated with smoking
                multipliers['squamous.cell.carcinoma'] *= 1.3
            elif smoking_status.lower() == 'former':
                years_quit = years_since_quit if years_since_quit else 20
                if years_quit < 15:
                    smoking_factor = 1.2  # +20% if quit recently (<15 years)
                else:
                    smoking_factor = 1.1  # +10% if quit longer ago
            else:  # never
                smoking_factor = 1.0
            
            total_risk_factor *= smoking_factor
            logger.debug(f"Smoking status '{smoking_status}': risk factor = {smoking_factor:.2f}")
        
        # Gender factor (males have slightly higher risk)
        if gender:
            gender_factor = 1.1 if gender.upper() == 'M' else 1.0
            total_risk_factor *= gender_factor
            logger.debug(f"Gender '{gender}': risk factor = {gender_factor:.2f}")
        
        # Symptoms factor
        if symptoms and len(symptoms) > 0:
            symptoms_factor = 1.0
            if 'hemoptysis' in symptoms:
                # Blood in sputum is a strong warning sign
                symptoms_factor = 1.25  # +25% risk
            elif 'cough' in symptoms:
                # Persistent cough
                symptoms_factor = 1.15  # +15% risk
            elif 'weight_loss' in symptoms:
                # Unexplained weight loss
                symptoms_factor = 1.10  # +10% risk
            elif 'chest_pain' in symptoms:
                # Chest pain
                symptoms_factor = 1.05  # +5% risk
            
            total_risk_factor *= symptoms_factor
            logger.debug(f"Symptoms: risk factor = {symptoms_factor:.2f}")
        
        # Family history factor
        if family_history:
            family_factor = 1.15  # +15% risk
            total_risk_factor *= family_factor
            logger.debug(f"Family history: risk factor = {family_factor:.2f}")
        
        # Apply risk to cancer classes (decrease normal probability, increase cancer probabilities)
        multipliers['normal'] = 1.0 / total_risk_factor  # Decrease normal probability
        multipliers['adenocarcinoma'] *= total_risk_factor
        multipliers['squamous.cell.carcinoma'] *= total_risk_factor
        multipliers['large.cell.carcinoma'] *= total_risk_factor
        
        logger.info(f"Clinical risk multipliers calculated: {multipliers}")
        return multipliers
    
    def apply_clinical_adjustment(
        self,
        image_scores: List[float],
        risk_multipliers: Dict[str, float],
        class_labels: List[str],
        image_weight: float = 0.7,
        clinical_weight: float = 0.3
    ) -> List[float]:
        """
        Apply late fusion: combine image predictions with clinical risk adjustments
        
        Late fusion combines the image-based predictions with clinical risk factors
        at the decision level. This approach:
        - Preserves the power of the image models
        - Adds clinical context for better accuracy
        - Handles missing clinical data gracefully
        
        Args:
            image_scores: Original prediction scores from ensemble model (normalized probabilities)
            risk_multipliers: Clinical risk multipliers for each class
            class_labels: List of class names in order (must match image_scores order)
            image_weight: Weight for image prediction (default 0.7 = 70%)
            clinical_weight: Weight for clinical adjustment (default 0.3 = 30%)
        
        Returns:
            Adjusted prediction scores (normalized probabilities)
        """
        # Convert image scores to numpy array
        image_array = np.array(image_scores, dtype=np.float32)
        
        # Get risk multipliers in same order as class labels
        risk_array = np.array([risk_multipliers.get(label, 1.0) for label in class_labels], dtype=np.float32)
        
        # Calculate clinical-adjusted scores (apply multipliers)
        clinical_adjusted = image_array * risk_array
        
        # Normalize clinical-adjusted scores to maintain probability distribution
        clinical_adjusted = clinical_adjusted / (np.sum(clinical_adjusted) + 1e-10)
        
        # Late fusion: weighted combination of image prediction and clinical adjustment
        # Formula: final = (image × image_weight) + (clinical_adjusted × clinical_weight)
        final_scores = (image_array * image_weight) + (clinical_adjusted * clinical_weight)
        
        # Normalize final scores to ensure they sum to 1.0 (valid probabilities)
        final_scores = final_scores / (np.sum(final_scores) + 1e-10)
        
        logger.debug(
            f"Late fusion applied: image_weight={image_weight}, clinical_weight={clinical_weight}\n"
            f"  Original: {[f'{s:.3f}' for s in image_scores]}\n"
            f"  Adjusted: {[f'{s:.3f}' for s in final_scores.tolist()]}"
        )
        
        return final_scores.tolist()
    
    def get_risk_summary(
        self,
        patient: Optional[Patient] = None,
        age: Optional[int] = None,
        smoking_status: Optional[str] = None,
        pack_years: Optional[float] = None
    ) -> Dict[str, any]:
        """
        Get a human-readable summary of clinical risk factors
        
        Returns:
            Dictionary with risk level and contributing factors
        """
        # Use patient object if provided, otherwise use individual parameters
        if patient:
            age = age or patient.age
            smoking_status = smoking_status or patient.smoking_status
            pack_years = pack_years or patient.pack_years
        
        risk_level = "Low"
        risk_factors = []
        
        # Age assessment
        if age:
            if age >= 65:
                risk_level = "High"
                risk_factors.append(f"Age {age} (high-risk age group)")
            elif age >= 50:
                risk_level = "Medium"
                risk_factors.append(f"Age {age} (moderate-risk age group)")
        
        # Smoking assessment
        if smoking_status:
            if smoking_status.lower() == 'current':
                risk_level = "High"
                if pack_years and pack_years > 20:
                    risk_factors.append(f"Current smoker with {pack_years:.1f} pack-years (very high risk)")
                else:
                    risk_factors.append("Current smoker (high risk)")
            elif smoking_status.lower() == 'former':
                risk_level = "Medium"
                risk_factors.append("Former smoker (moderate risk)")
        
        return {
            "risk_level": risk_level,
            "risk_factors": risk_factors
        }


# Global service instance
_clinical_risk_service: Optional[ClinicalRiskService] = None


def get_clinical_risk_service() -> ClinicalRiskService:
    """Get or create the global clinical risk service instance"""
    global _clinical_risk_service
    if _clinical_risk_service is None:
        _clinical_risk_service = ClinicalRiskService()
    return _clinical_risk_service

