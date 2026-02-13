"""
AI Analysis and Recommendations Service
Provides detailed analysis and personalized medical recommendations based on CT scan diagnosis
and patient clinical risk factors.

This service implements fully personalized recommendations that consider:
- Imaging prediction (diagnosis type and confidence)
- Patient clinical data (age, smoking status, pack-years, symptoms, family history)
- Risk profile assessment
- Personalized urgency levels
- Tailored treatment recommendations
- Smoking cessation support for current smokers
- Risk-adjusted timelines for consultations and diagnostics
"""

from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class RecommendationsService:
    """Service for generating AI-powered analysis and recommendations based on diagnosis"""
    
    def __init__(self):
        """Initialize the recommendations service"""
        pass
    
    def _calculate_patient_risk_profile(self, patient: Optional[any]) -> Dict[str, any]:
        """
        Calculate patient risk profile from clinical data
        
        Args:
            patient: Patient object with clinical data
            
        Returns:
            Dictionary with risk profile information:
            - is_high_risk: bool
            - risk_score: int (0-10)
            - risk_factors: List[str]
            - smoking_status: str or None
            - pack_years: float or None
            - age: int or None
            - has_symptoms: bool
            - has_family_history: bool
        """
        if not patient:
            return {
                "is_high_risk": False,
                "risk_score": 0,
                "risk_factors": [],
                "smoking_status": None,
                "pack_years": None,
                "age": None,
                "has_symptoms": False,
                "has_family_history": False
            }
        
        risk_factors = []
        risk_score = 0
        
        # Age assessment
        age = getattr(patient, 'age', None)
        if age:
            if age >= 70:
                risk_factors.append(f"Advanced age ({age} years)")
                risk_score += 3
            elif age >= 55:
                risk_factors.append(f"Age {age} (≥55)")
                risk_score += 2
            elif age >= 45:
                risk_score += 1
        
        # Smoking status assessment
        smoking_status = getattr(patient, 'smoking_status', None)
        pack_years = getattr(patient, 'pack_years', None)
        years_since_quit = getattr(patient, 'years_since_quit', None)
        
        if smoking_status:
            smoking_status_lower = smoking_status.lower()
            if smoking_status_lower == 'current':
                risk_factors.append("Current smoker")
                risk_score += 3
                if pack_years:
                    if pack_years >= 40:
                        risk_factors.append(f"Very high pack-years ({pack_years})")
                        risk_score += 2
                    elif pack_years >= 20:
                        risk_factors.append(f"High pack-years ({pack_years})")
                        risk_score += 1
            elif smoking_status_lower == 'former':
                risk_factors.append("Former smoker")
                risk_score += 1
                if pack_years and pack_years >= 20:
                    risk_factors.append(f"High pack-years ({pack_years})")
                    risk_score += 1
                if years_since_quit:
                    if years_since_quit < 5:
                        risk_factors.append(f"Quit <5 years ago")
                        risk_score += 1
                    elif years_since_quit < 15:
                        risk_score += 0.5
        
        # Family history
        family_history = getattr(patient, 'family_history_lung_cancer', False)
        if family_history:
            risk_factors.append("Family history of lung cancer")
            risk_score += 2
        
        # Symptoms assessment
        symptoms = getattr(patient, 'symptoms', None)
        has_symptoms = False
        if symptoms:
            if isinstance(symptoms, list):
                if len(symptoms) > 0:
                    has_symptoms = True
                    symptom_count = len(symptoms)
                    risk_factors.append(f"Presenting symptoms ({symptom_count} symptoms)")
                    risk_score += symptom_count
        
        # Gender (for some risk stratification)
        gender = getattr(patient, 'gender', None)
        
        # Calculate if high risk (score >= 4 is high risk for cancer patients)
        is_high_risk = risk_score >= 4
        
        return {
            "is_high_risk": is_high_risk,
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "smoking_status": smoking_status,
            "pack_years": pack_years,
            "years_since_quit": years_since_quit,
            "age": age,
            "has_symptoms": has_symptoms,
            "symptoms": symptoms if has_symptoms else [],
            "has_family_history": family_history,
            "gender": gender
        }
    
    def get_analysis_and_recommendations(
        self,
        diagnosis: str,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """
        Generate AI analysis and recommendations based on diagnosis
        
        Args:
            diagnosis: The predicted diagnosis (e.g., 'normal', 'adenocarcinoma', etc.)
            confidence: Confidence score (0-1)
            class_probabilities: Dictionary of all class probabilities
            
        Returns:
            Dictionary with analysis, recommendations, and next steps
        """
        diagnosis_lower = diagnosis.lower().replace('.', '_').replace(' ', '_')
        
        # Normalize diagnosis for matching
        if 'normal' in diagnosis_lower:
            return self._get_normal_recommendations(confidence, class_probabilities, patient)
        elif 'adenocarcinoma' in diagnosis_lower:
            return self._get_adenocarcinoma_recommendations(confidence, class_probabilities, patient)
        elif 'squamous' in diagnosis_lower:
            return self._get_squamous_cell_carcinoma_recommendations(confidence, class_probabilities, patient)
        elif 'large_cell' in diagnosis_lower or 'large.cell' in diagnosis_lower:
            return self._get_large_cell_carcinoma_recommendations(confidence, class_probabilities, patient)
        else:
            # Fallback for unknown diagnoses
            return self._get_generic_recommendations(diagnosis, confidence, class_probabilities, patient)
    
    def _get_normal_recommendations(
        self,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """Generate recommendations for normal CT scan - personalized based on patient risk"""
        
        # Determine confidence level
        confidence_level = "high" if confidence >= 0.8 else "moderate" if confidence >= 0.6 else "low"
        
        # Check if patient is high-risk
        is_high_risk = False
        risk_factors = []
        if patient:
            if patient.age and patient.age >= 55:
                is_high_risk = True
                risk_factors.append(f"Age {patient.age} (≥55)")
            smoking_status = getattr(patient, 'smoking_status', None)
            if smoking_status and smoking_status.lower() in ['current', 'former']:
                is_high_risk = True
                risk_factors.append(f"{smoking_status.capitalize()} smoker")
            if getattr(patient, 'family_history_lung_cancer', False):
                is_high_risk = True
                risk_factors.append("Family history of lung cancer")
        
        # Personalized summary based on risk
        if is_high_risk:
            summary = (
                "No signs of malignant pathology detected in the CT scan. However, "
                f"given your risk factors ({', '.join(risk_factors)}), routine screening "
                "is strongly recommended to maintain lung health."
            )
        else:
            summary = "No signs of malignant pathology detected in the CT scan."
        
        # Base recommendations
        recommendations = []
        
        if is_high_risk:
            # High-risk patients with normal scan need routine screening
            recommendations.append({
                "priority": "high",
                "title": "Routine Screening Recommended",
                "description": (
                    f"Despite the normal scan result, your risk factors ({', '.join(risk_factors)}) "
                    "indicate a higher baseline risk for lung cancer. Routine screening every 6-12 months "
                    "is strongly recommended to ensure early detection of any future changes."
                ),
                "timeline": "Schedule next screening in 6-12 months"
            })
            recommendations.append({
                "priority": "routine",
                "title": "Risk Factor Management",
                "description": (
                    "Work with your healthcare provider to manage modifiable risk factors. "
                    "If you smoke, consider cessation programs. Maintain regular follow-up appointments."
                ),
                "timeline": "Ongoing"
            })
        
        recommendations.extend([
            {
                "priority": "routine",
                "title": "Continue Routine Screening",
                "description": (
                    "Based on this scan, no immediate action is required. "
                    "Continue with routine lung health monitoring as recommended by your healthcare provider."
                ),
                "timeline": "Continue standard screening schedule"
            },
            {
                "priority": "routine",
                "title": "Radiologist Review Recommended",
                "description": (
                    "While the AI analysis suggests normal findings, this scan should "
                    "be reviewed by a qualified radiologist for comprehensive evaluation "
                    "and official medical interpretation."
                ),
                "timeline": "Within 1-2 weeks"
            },
            {
                "priority": "informational",
                "title": "Maintain Healthy Lifestyle",
                "description": (
                    "Continue maintaining good lung health through regular exercise, "
                    "avoiding smoking, and following your healthcare provider's guidelines."
                ),
                "timeline": "Ongoing"
            }
        ])
        
        analysis = {
            "summary": summary,
            "detailed_analysis": (
                "The AI analysis indicates that the lung tissue appears normal with no "
                "identifiable masses, nodules, or suspicious lesions. The scan shows "
                "typical lung architecture without evidence of cancer."
            ),
            "confidence_interpretation": (
                f"The model has {confidence_level} confidence ({confidence*100:.1f}%) "
                "in this normal diagnosis. However, this is an AI-assisted screening tool "
                "and should be reviewed by a qualified radiologist for final interpretation."
            ),
            "key_findings": [
                "No suspicious masses or nodules detected",
                "Normal lung architecture observed",
                "No signs of malignant pathology",
                "Clear lung fields visualized"
            ],
            "recommendations": recommendations,
            "next_steps": [
                "Schedule a follow-up appointment with your healthcare provider to review results",
                "Discuss this scan with a radiologist for professional interpretation",
                "Continue routine screening as recommended based on your risk factors",
                "Maintain regular lung health monitoring"
            ],
            "risk_level": "low" if not is_high_risk else "moderate",
            "urgency": "routine"
        }
        
        return analysis
    
    def _get_adenocarcinoma_recommendations(
        self,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """Generate personalized recommendations for adenocarcinoma diagnosis based on patient risk profile"""
        
        # Calculate patient risk profile
        risk_profile = self._calculate_patient_risk_profile(patient)
        is_high_risk = risk_profile["is_high_risk"]
        risk_factors = risk_profile["risk_factors"]
        smoking_status = risk_profile["smoking_status"]
        pack_years = risk_profile["pack_years"]
        age = risk_profile["age"]
        has_symptoms = risk_profile["has_symptoms"]
        
        confidence_level = "high" if confidence >= 0.7 else "moderate" if confidence >= 0.5 else "low"
        
        # Adjust urgency based on confidence AND risk profile
        # High-risk patients or very high confidence = critical urgency
        if confidence >= 0.85 or (is_high_risk and confidence >= 0.7):
            urgency = "critical"
            consultation_timeline = "Within 24-48 hours"
            diagnostic_timeline = "Within 3-5 days"
        elif is_high_risk or confidence >= 0.7:
            urgency = "high"
            consultation_timeline = "Within 1-3 days"
            diagnostic_timeline = "Within 1 week"
        else:
            urgency = "moderate"
            consultation_timeline = "Within 3-5 days"
            diagnostic_timeline = "Within 1-2 weeks"
        
        # Personalized summary based on risk factors
        if is_high_risk and risk_factors:
            risk_context = f" Given your risk factors ({', '.join(risk_factors[:3])}), "
            summary = (
                f"Adenocarcinoma detected with {confidence_level} confidence.{risk_context}"
                "immediate medical consultation and comprehensive diagnostic workup are critically important."
            )
        else:
            summary = (
                f"Adenocarcinoma detected with {confidence_level} confidence. "
                "Immediate medical consultation and further diagnostic workup recommended."
            )
        
        # Personalized detailed analysis
        detailed_analysis_parts = [
            "The AI analysis has identified characteristics consistent with adenocarcinoma, "
            "the most common type of non-small cell lung cancer."
        ]
        
        if smoking_status and smoking_status.lower() == 'current':
            detailed_analysis_parts.append(
                f"Given your current smoking status (pack-years: {pack_years if pack_years else 'unknown'}), "
                "smoking cessation is critical and should be addressed immediately as it affects treatment outcomes."
            )
        elif smoking_status and smoking_status.lower() == 'former':
            detailed_analysis_parts.append(
                f"As a former smoker, your risk profile is elevated. "
                "Adenocarcinoma can develop in both smokers and non-smokers, and early detection is crucial."
            )
        else:
            detailed_analysis_parts.append(
                "Adenocarcinoma can occur in both smokers and non-smokers. "
                "Early detection and treatment are crucial for better outcomes."
            )
        
        if age and age >= 70:
            detailed_analysis_parts.append(
                f"Given your age ({age} years), treatment decisions will need to consider "
                "comorbidities and overall health status for optimal personalized care."
            )
        
        if has_symptoms:
            detailed_analysis_parts.append(
                "The presence of symptoms suggests the disease may be at a stage requiring "
                "comprehensive staging and aggressive treatment planning."
            )
        
        detailed_analysis = " ".join(detailed_analysis_parts)
        
        # Build personalized recommendations
        recommendations = []
        
        # Oncology consultation - personalized urgency
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Immediate Oncology Consultation",
            "description": (
                f"Schedule an {'URGENT' if urgency == 'critical' else 'urgent'} appointment with an oncologist "
                "or pulmonary specialist for comprehensive evaluation and staging. "
                f"{'Time is critically important' if is_high_risk else 'Time is critical'} for treatment planning. "
                f"{'Given your risk profile, earlier consultation may be warranted.' if is_high_risk else ''}"
            ),
            "timeline": consultation_timeline
        })
        
        # Diagnostic workup - personalized based on risk
        diagnostic_description = (
            "Additional diagnostic tests may be required including:\n"
            "- Biopsy for histopathological confirmation\n"
            "- PET-CT scan for staging\n"
            "- Blood tests and biomarker analysis\n"
            "- Complete physical examination"
        )
        
        if has_symptoms:
            diagnostic_description += "\n- Assessment of symptom-related complications"
        
        if smoking_status and smoking_status.lower() == 'current':
            diagnostic_description += "\n- Pulmonary function tests (smoking may affect lung capacity)"
        
        if age and age >= 70:
            diagnostic_description += "\n- Comprehensive geriatric assessment for treatment planning"
        
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Comprehensive Diagnostic Workup",
            "description": diagnostic_description,
            "timeline": diagnostic_timeline
        })
        
        # Radiologist review - standard but with personalized urgency
        recommendations.append({
            "priority": "high",
            "title": "Radiologist Review",
            "description": (
                "This scan requires immediate review by a board-certified radiologist "
                "specializing in thoracic imaging for detailed assessment and staging."
            ),
            "timeline": "Within 24-48 hours" if urgency == "critical" else "Within 48 hours"
        })
        
        # Treatment planning - personalized based on risk factors
        treatment_description = (
            "Discuss treatment options with your medical team, which may include: "
            "surgery, chemotherapy, radiation therapy, targeted therapy, or "
            "immunotherapy depending on the stage and molecular profile."
        )
        
        if age and age >= 70:
            treatment_description += (
                " Given your age, treatment will be personalized to consider your "
                "overall health, comorbidities, and treatment tolerance."
            )
        
        if smoking_status and smoking_status.lower() == 'current':
            treatment_description += (
                " Smoking cessation is essential before and during treatment to optimize outcomes."
            )
        
        if is_high_risk:
            treatment_description += (
                " Your risk profile may influence treatment aggressiveness and staging considerations."
            )
        
        recommendations.append({
            "priority": "high",
            "title": "Treatment Planning Discussion",
            "description": treatment_description,
            "timeline": "After diagnostic confirmation"
        })
        
        # Add smoking cessation recommendation for current smokers
        if smoking_status and smoking_status.lower() == 'current':
            recommendations.append({
                "priority": "urgent",
                "title": "Immediate Smoking Cessation Support",
                "description": (
                    f"CRITICAL: Smoking cessation is essential immediately. Continuing to smoke with "
                    f"adenocarcinoma significantly worsens treatment outcomes, increases surgical risks, "
                    f"and reduces treatment effectiveness. Enroll in a smoking cessation program immediately. "
                    f"Your healthcare provider can connect you with resources including: "
                    f"nicotine replacement therapy, medications (varenicline, bupropion), "
                    f"and behavioral support programs. Quitting now can improve your surgical candidacy, "
                    f"reduce complications, and enhance treatment response."
                ),
                "timeline": "Immediately - before treatment begins"
            })
        
        # Add genetic testing recommendation for family history
        if risk_profile["has_family_history"]:
            recommendations.append({
                "priority": "high",
                "title": "Genetic Counseling and Testing",
                "description": (
                    "Given your family history of lung cancer, consider genetic counseling and testing. "
                    "This may inform treatment options, including targeted therapies, and help assess "
                    "risk for family members."
                ),
                "timeline": "During diagnostic workup"
            })
        
        # Personalized next steps
        next_steps = [
            "Contact your primary care physician immediately",
            f"Schedule {'URGENT' if urgency == 'critical' else 'urgent'} consultation with an oncologist or pulmonologist",
            "Prepare for additional diagnostic tests (biopsy, PET-CT, blood work)",
            "Gather previous medical records and imaging studies",
            "Bring a family member or support person to appointments",
            "Discuss treatment options and care plan with medical team"
        ]
        
        if smoking_status and smoking_status.lower() == 'current':
            next_steps.insert(2, "Enroll in smoking cessation program immediately")
        
        if has_symptoms:
            next_steps.insert(3, "Document all symptoms and their timeline for your medical team")
        
        if age and age >= 70:
            next_steps.append("Prepare list of all medications and comorbidities for treatment planning")
        
        # Personalized additional notes
        additional_notes = (
            "Adenocarcinoma is treatable, especially when detected early. "
            "Modern treatment options including targeted therapies and immunotherapy "
            "have significantly improved outcomes. Early intervention is key."
        )
        
        if smoking_status and smoking_status.lower() == 'current':
            additional_notes += (
                " Most importantly, quitting smoking immediately is one of the most critical "
                "steps you can take to improve your treatment outcomes and survival."
            )
        
        if is_high_risk:
            additional_notes += (
                f" Your risk factors ({', '.join(risk_factors[:3])}) suggest this requires "
                "aggressive, comprehensive care. Working closely with your medical team is essential."
            )
        
        analysis = {
            "summary": summary,
            "detailed_analysis": detailed_analysis,
            "confidence_interpretation": (
                f"The model indicates {confidence_level} confidence ({confidence*100:.1f}%) "
                "for adenocarcinoma. This finding requires immediate professional medical "
                "evaluation by an oncologist and radiologist."
            ),
            "key_findings": [
                "Characteristics consistent with adenocarcinoma detected",
                "Suspicious lesion or mass identified in lung tissue",
                "Features typical of non-small cell lung cancer",
                "Requires immediate medical evaluation"
            ] + ([f"Patient risk factors: {', '.join(risk_factors[:3])}"] if risk_factors else []),
            "recommendations": recommendations,
            "next_steps": next_steps,
            "risk_level": "critical" if urgency == "critical" else "high",
            "urgency": urgency,
            "additional_notes": additional_notes
        }
        
        return analysis
    
    def _get_squamous_cell_carcinoma_recommendations(
        self,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """Generate personalized recommendations for squamous cell carcinoma diagnosis based on patient risk profile"""
        
        # Calculate patient risk profile
        risk_profile = self._calculate_patient_risk_profile(patient)
        is_high_risk = risk_profile["is_high_risk"]
        risk_factors = risk_profile["risk_factors"]
        smoking_status = risk_profile["smoking_status"]
        pack_years = risk_profile["pack_years"]
        age = risk_profile["age"]
        has_symptoms = risk_profile["has_symptoms"]
        
        confidence_level = "high" if confidence >= 0.7 else "moderate" if confidence >= 0.5 else "low"
        
        # Squamous cell carcinoma is strongly associated with smoking - adjust urgency accordingly
        # High-risk patients (especially smokers) or very high confidence = critical urgency
        if confidence >= 0.85 or (is_high_risk and confidence >= 0.7):
            urgency = "critical"
            consultation_timeline = "Within 24-48 hours"
            diagnostic_timeline = "Within 3-5 days"
        elif is_high_risk or confidence >= 0.7:
            urgency = "high"
            consultation_timeline = "Within 1-3 days"
            diagnostic_timeline = "Within 1 week"
        else:
            urgency = "moderate"
            consultation_timeline = "Within 3-5 days"
            diagnostic_timeline = "Within 1-2 weeks"
        
        # Personalized summary - squamous is strongly linked to smoking
        if smoking_status and smoking_status.lower() in ['current', 'former']:
            smoking_context = (
                f"Squamous cell carcinoma is strongly associated with smoking history. "
                f"Given your {smoking_status.lower()} smoking status"
            )
            if pack_years:
                smoking_context += f" ({pack_years} pack-years)"
            smoking_context += ", "
        else:
            smoking_context = ""
        
        if is_high_risk and risk_factors:
            risk_context = f" Combined with your risk factors ({', '.join(risk_factors[:3])}), "
        else:
            risk_context = " "
        
        summary = (
            f"Squamous cell carcinoma detected with {confidence_level} confidence. "
            f"{smoking_context}{risk_context}"
            "immediate medical consultation and comprehensive diagnostic evaluation are critically important."
        )
        
        # Personalized detailed analysis
        detailed_analysis_parts = [
            "The AI analysis has identified features consistent with squamous cell carcinoma, "
            "a type of non-small cell lung cancer that typically develops in the central airways of the lung."
        ]
        
        if smoking_status:
            if smoking_status.lower() == 'current':
                detailed_analysis_parts.append(
                    f"Squamous cell carcinoma is STRONGLY associated with current smoking. "
                    f"Your current smoking status (pack-years: {pack_years if pack_years else 'unknown'}) "
                    "significantly increases the urgency for smoking cessation, which is critical for "
                    "treatment success. Squamous cell carcinoma in active smokers often presents more "
                    "aggressively and requires immediate intervention."
                )
            elif smoking_status.lower() == 'former':
                detailed_analysis_parts.append(
                    f"As a former smoker with {pack_years if pack_years else 'significant'} pack-years, "
                    "your risk profile aligns with squamous cell carcinoma. This type of cancer is "
                    "most commonly associated with smoking history, even after quitting."
                )
        
        if not smoking_status or smoking_status.lower() == 'never':
            detailed_analysis_parts.append(
                "While squamous cell carcinoma is most common in smokers, it can occur in non-smokers. "
                "The central airway location requires careful evaluation of airway involvement and "
                "potential complications."
            )
        
        if age and age >= 70:
            detailed_analysis_parts.append(
                f"Given your age ({age} years), treatment planning will need to balance aggressiveness "
                "with overall health and comorbidities, especially considering potential airway involvement."
            )
        
        if has_symptoms:
            detailed_analysis_parts.append(
                "The presence of symptoms, particularly if they involve breathing difficulties, "
                "may indicate central airway involvement, which requires specialized management."
            )
        
        detailed_analysis = " ".join(detailed_analysis_parts)
        
        # Build personalized recommendations
        recommendations = []
        
        # Oncology consultation - personalized urgency
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Immediate Oncology Consultation",
            "description": (
                f"Schedule an {'URGENT' if urgency == 'critical' else 'urgent'} appointment with an oncologist "
                "or thoracic surgeon for comprehensive evaluation, staging, and treatment planning. "
                f"{'Given the aggressive nature of squamous cell carcinoma and your risk profile, ' if is_high_risk else ''}"
                "early intervention is critical. Central airway involvement may require specialized expertise."
            ),
            "timeline": consultation_timeline
        })
        
        # Diagnostic confirmation - personalized based on risk
        diagnostic_description = (
            "Additional diagnostic tests are essential:\n"
            "- Bronchoscopy with biopsy for confirmation (CRITICAL for central airway tumors)\n"
            "- PET-CT scan for staging and metastasis evaluation\n"
            "- Complete blood count and comprehensive metabolic panel\n"
            "- Assessment of airway involvement and obstruction risk"
        )
        
        if has_symptoms:
            diagnostic_description += "\n- Pulmonary function tests to assess breathing capacity"
            diagnostic_description += "\n- Assessment of symptom-related complications"
        
        if smoking_status and smoking_status.lower() == 'current':
            diagnostic_description += "\n- Preoperative pulmonary function testing (critical before surgery)"
            diagnostic_description += "\n- Assessment of smoking-related comorbidities (COPD, cardiovascular)"
        
        if age and age >= 70:
            diagnostic_description += "\n- Comprehensive geriatric assessment"
            diagnostic_description += "\n- Cardiac evaluation for treatment tolerance"
        
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Diagnostic Confirmation",
            "description": diagnostic_description,
            "timeline": diagnostic_timeline
        })
        
        # Thoracic imaging review
        recommendations.append({
            "priority": "high",
            "title": "Thoracic Imaging Review",
            "description": (
                "Comprehensive review by a thoracic radiologist to assess: "
                "tumor size, location in central airways, involvement of adjacent structures, "
                "airway obstruction risk, and potential spread to lymph nodes or other organs."
            ),
            "timeline": "Within 24-48 hours" if urgency == "critical" else "Within 48 hours"
        })
        
        # Treatment planning - personalized based on risk factors
        treatment_description = (
            "Treatment options may include: "
            "surgical resection (if localized and resectable), chemotherapy, radiation therapy, "
            "targeted therapy, or combination approaches based on staging and patient factors. "
            "Central airway location may require specialized surgical approaches or neoadjuvant therapy."
        )
        
        if smoking_status and smoking_status.lower() == 'current':
            treatment_description += (
                " CRITICAL: Smoking cessation is mandatory before surgery or during treatment. "
                "Active smoking significantly increases surgical complications and reduces treatment effectiveness."
            )
        
        if age and age >= 70:
            treatment_description += (
                " Given your age, treatment decisions will balance aggressiveness with overall health status."
            )
        
        if is_high_risk:
            treatment_description += (
                " Your risk profile may indicate the need for more aggressive treatment approaches."
            )
        
        recommendations.append({
            "priority": "high",
            "title": "Treatment Planning",
            "description": treatment_description,
            "timeline": "After diagnostic confirmation"
        })
        
        # CRITICAL smoking cessation for squamous (strongly associated with smoking)
        if smoking_status and smoking_status.lower() == 'current':
            recommendations.append({
                "priority": "urgent",
                "title": "IMMEDIATE Smoking Cessation (MANDATORY)",
                "description": (
                    f"CRITICAL FOR SQUAMOUS CELL CARCINOMA: Smoking cessation is absolutely mandatory immediately. "
                    f"Squamous cell carcinoma is strongly linked to smoking, and continuing to smoke will: "
                    f"worsen outcomes, increase surgical complications, reduce treatment effectiveness, "
                    f"increase risk of second primary cancers, and significantly reduce survival. "
                    f"Your pack-year history ({pack_years if pack_years else 'significant'}) indicates "
                    f"substantial exposure. Enroll in an intensive smoking cessation program immediately. "
                    f"Options include: nicotine replacement therapy, medications (varenicline, bupropion), "
                    f"behavioral counseling, and support groups. Your medical team can coordinate this. "
                    f"Quitting now is essential before any treatment begins."
                ),
                "timeline": "IMMEDIATELY - before any treatment or surgery"
            })
        elif smoking_status and smoking_status.lower() == 'former':
            recommendations.append({
                "priority": "routine",
                "title": "Maintain Smoking Cessation",
                "description": (
                    "Continue to avoid smoking completely. As a former smoker with squamous cell carcinoma, "
                    "avoiding any return to smoking is essential for your health and treatment outcomes."
                ),
                "timeline": "Ongoing"
            })
        
        # Add airway management for squamous (central location)
        recommendations.append({
            "priority": "high",
            "title": "Airway Management Assessment",
            "description": (
                "Squamous cell carcinoma often involves central airways. Assess for: "
                "airway obstruction risk, need for airway stenting, bronchoscopic interventions, "
                "and coordination with interventional pulmonology if needed."
            ),
            "timeline": "During diagnostic workup"
        })
        
        # Personalized next steps
        next_steps = [
            "Contact your primary care physician immediately",
            f"Schedule {'URGENT' if urgency == 'critical' else 'urgent'} consultation with an oncologist or thoracic surgeon",
            "Prepare for diagnostic procedures (bronchoscopy, biopsy, PET-CT)",
            "Complete staging workup to determine extent of disease",
            "Discuss treatment options with your medical team"
        ]
        
        if smoking_status and smoking_status.lower() == 'current':
            next_steps.insert(2, "Enroll in immediate intensive smoking cessation program (MANDATORY)")
        
        if has_symptoms:
            next_steps.insert(3, "Monitor breathing difficulties and report immediately if worsening")
        
        next_steps.extend([
            "Coordinate with interventional pulmonology for airway assessment if needed",
            "Prepare for potential surgical or neoadjuvant treatment planning"
        ])
        
        # Personalized additional notes
        additional_notes = (
            "Squamous cell carcinoma treatment has advanced significantly. "
            "Treatment approaches depend on stage, location, and patient factors. "
            "Early detection and comprehensive care improve outcomes."
        )
        
        if smoking_status and smoking_status.lower() == 'current':
            additional_notes += (
                " MOST CRITICAL: Quitting smoking immediately is the single most important step you can take. "
                "This is not optional - it's essential for treatment success and survival."
            )
        
        if is_high_risk:
            additional_notes += (
                f" Your risk factors ({', '.join(risk_factors[:3])}) combined with squamous cell carcinoma "
                "require aggressive, comprehensive treatment. The central airway location requires specialized care."
            )
        
        analysis = {
            "summary": summary,
            "detailed_analysis": detailed_analysis,
            "confidence_interpretation": (
                f"The model indicates {confidence_level} confidence ({confidence*100:.1f}%) "
                "for squamous cell carcinoma. This finding requires immediate professional "
                "medical evaluation and diagnostic confirmation."
            ),
            "key_findings": [
                "Characteristics consistent with squamous cell carcinoma detected",
                "Suspicious lesion identified in central lung regions",
                "Features typical of non-small cell lung cancer",
                "Requires immediate medical evaluation"
            ] + ([f"Patient risk factors: {', '.join(risk_factors[:3])}"] if risk_factors else []),
            "recommendations": recommendations,
            "next_steps": next_steps,
            "risk_level": "critical" if urgency == "critical" else "high",
            "urgency": urgency,
            "additional_notes": additional_notes
        }
        
        return analysis
    
    def _get_large_cell_carcinoma_recommendations(
        self,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """Generate personalized recommendations for large cell carcinoma diagnosis based on patient risk profile"""
        
        # Calculate patient risk profile
        risk_profile = self._calculate_patient_risk_profile(patient)
        is_high_risk = risk_profile["is_high_risk"]
        risk_factors = risk_profile["risk_factors"]
        smoking_status = risk_profile["smoking_status"]
        pack_years = risk_profile["pack_years"]
        age = risk_profile["age"]
        has_symptoms = risk_profile["has_symptoms"]
        
        confidence_level = "high" if confidence >= 0.7 else "moderate" if confidence >= 0.5 else "low"
        
        # Large cell carcinoma is aggressive - adjust urgency based on risk profile
        # High-risk patients or very high confidence = critical urgency
        if confidence >= 0.85 or (is_high_risk and confidence >= 0.7):
            urgency = "critical"
            consultation_timeline = "Within 24-48 hours"
            diagnostic_timeline = "Within 3-5 days"
        elif is_high_risk or confidence >= 0.7:
            urgency = "high"
            consultation_timeline = "Within 1-3 days"
            diagnostic_timeline = "Within 1 week"
        else:
            urgency = "high"  # Large cell is always high urgency due to aggressiveness
            consultation_timeline = "Within 2-4 days"
            diagnostic_timeline = "Within 1 week"
        
        # Personalized summary - large cell is aggressive
        if is_high_risk and risk_factors:
            risk_context = f" Given your risk factors ({', '.join(risk_factors[:3])}) and "
        else:
            risk_context = ""
        
        summary = (
            f"Large cell carcinoma detected with {confidence_level} confidence. "
            f"{risk_context}the aggressive nature of this cancer type, immediate medical consultation "
            "and comprehensive diagnostic workup are essential."
        )
        
        # Personalized detailed analysis
        detailed_analysis_parts = [
            "The AI analysis has identified characteristics consistent with large cell carcinoma, "
            "a type of non-small cell lung cancer. Large cell carcinoma can be more aggressive "
            "and may grow and spread more quickly than other subtypes."
        ]
        
        if smoking_status:
            if smoking_status.lower() == 'current':
                detailed_analysis_parts.append(
                    f"Given your current smoking status (pack-years: {pack_years if pack_years else 'unknown'}), "
                    "smoking cessation is critically important. Large cell carcinoma combined with active smoking "
                    "can present very aggressively. Quitting smoking immediately is essential for treatment success."
                )
            elif smoking_status.lower() == 'former':
                detailed_analysis_parts.append(
                    f"As a former smoker with {pack_years if pack_years else 'significant'} pack-years, "
                    "your risk profile aligns with large cell carcinoma, which is often associated with smoking history."
                )
        
        if age and age >= 70:
            detailed_analysis_parts.append(
                f"Given your age ({age} years) and the aggressive nature of large cell carcinoma, "
                "treatment decisions will need to balance aggressiveness with your overall health status "
                "and treatment tolerance. Close monitoring is essential."
            )
        
        if has_symptoms:
            detailed_analysis_parts.append(
                "The presence of symptoms may indicate rapid disease progression, which requires "
                "immediate comprehensive staging and aggressive treatment planning."
            )
        
        detailed_analysis_parts.append(
            "Comprehensive evaluation and prompt treatment are crucial due to the potentially aggressive nature."
        )
        
        detailed_analysis = " ".join(detailed_analysis_parts)
        
        # Build personalized recommendations
        recommendations = []
        
        # Oncology consultation - personalized urgency
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Immediate Oncology Consultation",
            "description": (
                f"Schedule an {'URGENT' if urgency == 'critical' else 'urgent'} appointment with an oncologist "
                "for comprehensive evaluation. Large cell carcinoma requires prompt assessment and "
                f"aggressive treatment planning.{' Given your risk profile, this is critically important.' if is_high_risk else ''} "
                "The aggressive nature of large cell carcinoma means time is of the essence."
            ),
            "timeline": consultation_timeline
        })
        
        # Comprehensive staging workup - personalized based on risk
        staging_description = (
            "Complete diagnostic evaluation including:\n"
            "- Biopsy for histopathological confirmation\n"
            "- PET-CT scan for accurate staging (aggressive tumors may have metastases)\n"
            "- Brain MRI (large cell carcinoma has higher risk of brain metastases)\n"
            "- Complete laboratory workup including tumor markers\n"
            "- Assessment of molecular biomarkers and PD-L1 status (for immunotherapy)"
        )
        
        if has_symptoms:
            staging_description += "\n- Assessment of symptom-related complications"
            staging_description += "\n- Evaluation for paraneoplastic syndromes"
        
        if smoking_status and smoking_status.lower() == 'current':
            staging_description += "\n- Preoperative pulmonary function testing"
            staging_description += "\n- Assessment of smoking-related comorbidities"
        
        if age and age >= 70:
            staging_description += "\n- Comprehensive geriatric assessment"
            staging_description += "\n- Cardiac and renal function evaluation for treatment tolerance"
        
        recommendations.append({
            "priority": "urgent" if urgency in ["critical", "high"] else "high",
            "title": "Comprehensive Staging Workup",
            "description": staging_description,
            "timeline": diagnostic_timeline
        })
        
        # Multi-disciplinary team review - always important for large cell
        recommendations.append({
            "priority": "high",
            "title": "Multi-Disciplinary Team Review",
            "description": (
                "Large cell carcinoma benefits from evaluation by a multi-disciplinary tumor board including "
                "oncologists, thoracic surgeons, radiation oncologists, and pathologists. "
                f"{'Given your risk profile, comprehensive team input is essential for optimal care.' if is_high_risk else ''}"
            ),
            "timeline": "Within 1 week" if urgency == "critical" else "Within 1-2 weeks"
        })
        
        # Aggressive treatment planning - personalized based on risk factors
        treatment_description = (
            "Treatment may require aggressive approaches including: "
            "chemotherapy, radiation therapy, surgery (if resectable), "
            "targeted therapy, or immunotherapy based on molecular profiling and disease stage. "
            "Large cell carcinoma often requires combination therapy."
        )
        
        if age and age >= 70:
            treatment_description += (
                " Given your age, treatment decisions will balance aggressiveness with overall "
                "health status and treatment tolerance, but large cell carcinoma typically requires "
                "more intensive treatment approaches."
            )
        
        if smoking_status and smoking_status.lower() == 'current':
            treatment_description += (
                " Smoking cessation is mandatory before and during treatment to optimize outcomes "
                "and reduce complications."
            )
        
        if is_high_risk:
            treatment_description += (
                " Your risk profile combined with the aggressive nature of large cell carcinoma "
                "may indicate the need for very aggressive treatment approaches, possibly including "
                "neoadjuvant therapy before surgery."
            )
        
        recommendations.append({
            "priority": "high",
            "title": "Aggressive Treatment Planning",
            "description": treatment_description,
            "timeline": "After diagnostic confirmation"
        })
        
        # Add smoking cessation recommendation for current smokers
        if smoking_status and smoking_status.lower() == 'current':
            recommendations.append({
                "priority": "urgent",
                "title": "Immediate Smoking Cessation Support",
                "description": (
                    f"CRITICAL: Smoking cessation is essential immediately. Large cell carcinoma is aggressive, "
                    f"and continuing to smoke will significantly worsen outcomes, increase complications, "
                    f"and reduce treatment effectiveness. Your pack-year history ({pack_years if pack_years else 'significant'}) "
                    f"indicates substantial exposure. Enroll in an intensive smoking cessation program immediately. "
                    f"Quitting now can improve your surgical candidacy, reduce complications, and enhance treatment response."
                ),
                "timeline": "IMMEDIATELY - before treatment begins"
            })
        
        # Add brain metastasis monitoring (higher risk with large cell)
        recommendations.append({
            "priority": "high",
            "title": "Brain Metastasis Monitoring",
            "description": (
                "Large cell carcinoma has a higher risk of brain metastases. Brain MRI is recommended "
                "as part of staging, and ongoing surveillance may be needed. Report any neurological "
                "symptoms immediately."
            ),
            "timeline": "During staging workup and ongoing"
        })
        
        # Personalized next steps
        next_steps = [
            "Contact your primary care physician immediately",
            f"Schedule {'URGENT' if urgency == 'critical' else 'urgent'} oncology consultation",
            "Complete comprehensive staging workup",
            "Obtain biopsy for histopathological confirmation",
            "Discuss aggressive treatment options with medical team",
            "Prepare for multi-disciplinary care approach"
        ]
        
        if smoking_status and smoking_status.lower() == 'current':
            next_steps.insert(2, "Enroll in immediate intensive smoking cessation program")
        
        if has_symptoms:
            next_steps.insert(3, "Monitor symptoms closely and report any changes immediately")
        
        next_steps.extend([
            "Undergo brain MRI as part of staging (higher metastasis risk)",
            "Prepare for potential aggressive treatment protocols",
            "Coordinate with multi-disciplinary tumor board"
        ])
        
        # Personalized additional notes
        additional_notes = (
            "Large cell carcinoma can be more challenging to treat due to its aggressive nature. "
            "However, modern treatment approaches including immunotherapy and targeted therapies "
            "have shown promise. Comprehensive staging and personalized treatment are essential."
        )
        
        if smoking_status and smoking_status.lower() == 'current':
            additional_notes += (
                " Most importantly, quitting smoking immediately is critical for treatment success. "
                "The aggressive nature of large cell carcinoma requires optimal treatment conditions."
            )
        
        if is_high_risk:
            additional_notes += (
                f" Your risk factors ({', '.join(risk_factors[:3])}) combined with the aggressive nature "
                "of large cell carcinoma require very aggressive, comprehensive care. Working closely with "
                "your multi-disciplinary medical team is essential."
            )
        
        additional_notes += (
            " Due to the higher risk of brain metastases, ongoing neurological monitoring may be necessary."
        )
        
        analysis = {
            "summary": summary,
            "detailed_analysis": detailed_analysis,
            "confidence_interpretation": (
                f"The model indicates {confidence_level} confidence ({confidence*100:.1f}%) "
                "for large cell carcinoma. This finding requires immediate professional medical "
                "evaluation and comprehensive diagnostic assessment."
            ),
            "key_findings": [
                "Characteristics consistent with large cell carcinoma detected",
                "Suspicious lesion with features of aggressive growth pattern",
                "Features typical of non-small cell lung cancer",
                "Requires immediate comprehensive evaluation",
                "Higher risk of aggressive behavior and metastases"
            ] + ([f"Patient risk factors: {', '.join(risk_factors[:3])}"] if risk_factors else []),
            "recommendations": recommendations,
            "next_steps": next_steps,
            "risk_level": "critical" if urgency == "critical" else "high",
            "urgency": urgency,
            "additional_notes": additional_notes
        }
        
        return analysis
    
    def _get_generic_recommendations(
        self,
        diagnosis: str,
        confidence: float,
        class_probabilities: Dict[str, float],
        patient: Optional[any] = None
    ) -> Dict[str, any]:
        """Generate generic recommendations for unknown diagnosis types"""
        
        analysis = {
            "summary": f"Abnormal findings detected. Further medical evaluation recommended.",
            "detailed_analysis": (
                "The AI analysis has identified abnormal findings in the CT scan that require "
                "professional medical interpretation. The specific diagnosis requires confirmation "
                "through additional diagnostic procedures."
            ),
            "recommendations": [
                {
                    "priority": "high",
                    "title": "Medical Consultation",
                    "description": "Schedule an appointment with your healthcare provider to review these findings.",
                    "timeline": "Within 1 week"
                }
            ],
            "next_steps": [
                "Consult with your primary care physician",
                "Schedule radiology review",
                "Prepare for additional diagnostic tests if needed"
            ],
            "risk_level": "moderate",
            "urgency": "moderate"
        }
        
        return analysis


# Global service instance
_recommendations_service: Optional[RecommendationsService] = None


def get_recommendations_service() -> RecommendationsService:
    """Get or create the global recommendations service instance"""
    global _recommendations_service
    if _recommendations_service is None:
        _recommendations_service = RecommendationsService()
    return _recommendations_service

