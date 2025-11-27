"""
Prediction endpoint for ensemble lung cancer diagnosis
Handles file upload and returns diagnosis using DenseNet121 + ResNet50 ensemble
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
import os
from pathlib import Path
import tempfile

from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.patient import Patient
from app.models.ct_scan import CTScan
from app.api.v1.dependencies import get_current_user
from app.services.ensemble_model_service import get_ensemble_service
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()


class PredictionResponse(BaseModel):
    """Response model for prediction endpoint"""
    status: str
    message: str
    prediction: str  # Frontend expects 'prediction' not 'diagnosis'
    confidence: float
    all_scores: list[float]
    class_probabilities: dict[str, float]  # Map class names to probabilities
    ensemble_scores: Optional[list[float]] = None
    densenet_scores: Optional[list[float]] = None
    resnet_scores: Optional[list[float]] = None
    safety_threshold_triggered: Optional[bool] = None
    adenocarcinoma_probability: Optional[float] = None
    grad_cam_image_path: Optional[str] = None  # Path to Grad-CAM visualization
    scan_id: Optional[int] = None  # Database ID of saved scan
    recommendations: Optional[dict] = None  # AI analysis and recommendations
    clinical_adjusted: Optional[bool] = None  # Whether clinical data was used for adjustment


@router.post("/predict", response_model=PredictionResponse)
async def predict_lung_scan(
    file: UploadFile = File(...),
    patient_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Predict lung scan using ensemble model (DenseNet121 + ResNet50).
    
    Uses soft-vote ensemble (averages probabilities from both models) and applies
    intelligent safety threshold: Only overrides to Adenocarcinoma if it's already
    the top prediction (>=0.25) OR if its probability is very high (>0.5).
    This ensures correct classifications while catching high-risk cases.
    
    Args:
        file: Uploaded image file (PNG, JPG, DICOM, etc.)
        patient_id: Optional patient ID (if provided, uses that patient's clinical data for multi-modal AI)
        db: Database session
        current_user: Authenticated user
        
    Returns:
        PredictionResponse with:
            - prediction: Final diagnosis label (adenocarcinoma, squamous.cell.carcinoma, etc.)
            - confidence: Confidence score (0-1)
            - all_scores: Ensemble probabilities for all 4 classes
            - class_probabilities: Dictionary mapping class names to probabilities
            - Additional model-specific scores, safety threshold info, and Grad-CAM path
    """
    # Validate file type
    file_ext = Path(file.filename).suffix.lower()
    allowed_extensions = [".jpg", ".jpeg", ".png", ".dcm", ".dicom"]
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Validate file size
    file_content = await file.read()
    file_size = len(file_content)
    
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / (1024*1024):.1f} MB"
        )
    
    # Save uploaded file permanently (for database storage)
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename for permanent storage
    file_ext = Path(file.filename).suffix.lower()
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = upload_dir / unique_filename
    
    try:
        # Save uploaded file permanently
        with open(file_path, "wb") as saved_file:
            saved_file.write(file_content)
        
        saved_file_path = str(file_path)
        
        logger.info(
            f"📥 File uploaded: {file.filename} ({file_size / 1024:.2f} KB) "
            f"by user {current_user.username}"
        )
        
        # Handle patient creation/selection (needed for database record)
        patient = None
        
        if patient_id:
            # Use provided patient_id (hospital workflow: admin created patient)
            # Clinicians can use any patient in the system (created by admins)
            patient = db.query(Patient).filter(
                Patient.id == patient_id
            ).first()
            
            if not patient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Patient not found. Please select a valid patient."
                )
            logger.info(f"✅ Using existing patient: {patient.name} (ID: {patient.id})")
        else:
            # Fallback: Check if user has a patient, otherwise create one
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
                logger.info(f"✅ Created patient record for user: {current_user.username}")
        
        # ⭐ SAFETY CHECK: Minimal photo detection - Only rejects obvious portraits
        # Allows all grayscale images and DICOM files (CT scans are grayscale)
        # This check is separate from model prediction logic and won't affect analysis
        try:
            from PIL import Image
            import numpy as np
            
            # Quick check: If it's a DICOM file, automatically allow it
            if file_ext in ['.dcm', '.dicom']:
                logger.info(f"✅ DICOM file detected - validation passed: {file.filename}")
            else:
                # For image files, do a minimal portrait photo check
                img = Image.open(saved_file_path)
                img_array = np.array(img)
                
                # Convert to RGB if needed
                if len(img_array.shape) == 2:
                    # Grayscale image - definitely allow it (CT scans are grayscale)
                    logger.info(f"✅ Grayscale image detected - validation passed: {file.filename}")
                else:
                    # Color image - check for portrait photos
                    if img_array.shape[2] == 4:
                        rgb_array = img_array[:, :, :3]  # Remove alpha channel
                    else:
                        rgb_array = img_array
                    
                    # Enhanced photo detection - Multiple checks to catch internet photos
                    r = rgb_array[:, :, 0].astype(np.float32)
                    g = rgb_array[:, :, 1].astype(np.float32)
                    b = rgb_array[:, :, 2].astype(np.float32)
                    
                    # 1. Skin tone detection (multiple skin tone ranges for better detection)
                    # Standard skin tone range
                    skin_mask_1 = (r > 95) & (g > 40) & (b > 20) & \
                                  (r > g) & (g > b) & \
                                  ((r - g) > 15) & \
                                  (r > b)
                    # Extended range for darker/lighter skin tones
                    skin_mask_2 = (r > 80) & (g > 50) & (b > 20) & \
                                  (r > g * 0.8) & (g > b * 1.2)
                    # Combine skin tone masks
                    skin_mask = skin_mask_1 | skin_mask_2
                    skin_tone_ratio = float(np.sum(skin_mask) / (rgb_array.shape[0] * rgb_array.shape[1]))
                    
                    # 2. Calculate color saturation (photos have high saturation)
                    max_channel = np.max(rgb_array, axis=2).astype(np.float32)
                    min_channel = np.min(rgb_array, axis=2).astype(np.float32)
                    delta = max_channel - min_channel
                    saturation = float(np.mean(delta / (max_channel + 1e-6)))
                    
                    # 3. Color variance check (photos have high color variance)
                    channel_variance = np.var([np.std(rgb_array[:, :, 0]), 
                                              np.std(rgb_array[:, :, 1]), 
                                              np.std(rgb_array[:, :, 2])])
                    normalized_variance = float(channel_variance / (255.0 ** 2))
                    
                    # 4. Grayscale ratio check (photos have low grayscale ratio)
                    rg_diff = np.mean(np.abs(r - g))
                    gb_diff = np.mean(np.abs(g - b))
                    rb_diff = np.mean(np.abs(r - b))
                    avg_diff = (rg_diff + gb_diff + rb_diff) / 3.0
                    grayscale_ratio = 1.0 - (avg_diff / 255.0)
                    
                    # Log all metrics for debugging
                    logger.info(
                        f"🔍 Photo validation metrics for {file.filename}: "
                        f"skin_tone={skin_tone_ratio:.2%}, saturation={saturation:.3f}, "
                        f"color_variance={normalized_variance:.3f}, grayscale={grayscale_ratio:.2%}"
                    )
                    
                    # STRICT REJECTION CRITERIA - Reject if ANY of these indicate a photo:
                    # Photos have: high skin tones OR (high saturation AND high color variance) OR (low grayscale AND high saturation)
                    rejection_reason = None
                    
                    # Check 1: Skin tones (most reliable for portraits)
                    if skin_tone_ratio > 0.05:  # Lowered from 0.10 - catch more photos
                        rejection_reason = (
                            f"Portrait photograph detected (skin tones: {skin_tone_ratio:.1%}). "
                            f"CT scans do not contain photographs of people."
                        )
                    
                    # Check 2: High saturation + high color variance (indicates natural photos)
                    elif saturation > 0.20 and normalized_variance > 0.08:
                        rejection_reason = (
                            f"Color photograph detected (saturation: {saturation:.2f}, "
                            f"color variance: {normalized_variance:.3f}). CT scans are grayscale medical images."
                        )
                    
                    # Check 3: Low grayscale ratio + high saturation (color photo characteristics)
                    elif grayscale_ratio < 0.85 and saturation > 0.18:
                        rejection_reason = (
                            f"Color image detected (grayscale ratio: {grayscale_ratio:.1%}, "
                            f"saturation: {saturation:.2f}). CT scans are primarily grayscale."
                        )
                    
                    # Reject if any condition met
                    if rejection_reason:
                        # Clean up the rejected file
                        if file_path.exists():
                            try:
                                os.remove(file_path)
                                logger.warning(f"🧹 Rejected and cleaned up portrait photo: {unique_filename}")
                            except Exception as cleanup_err:
                                logger.warning(f"⚠️ Failed to cleanup rejected file: {cleanup_err}")
                        
                        logger.warning(
                            f"🚫 REJECTED photo: {file.filename} - {rejection_reason}"
                        )
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Please upload a valid CT scan image."
                        )
                    
                    # Log successful validation
                    logger.info(
                        f"✅ Photo check passed: {file.filename} - "
                        f"appears to be a valid medical image (grayscale: {grayscale_ratio:.1%})"
                    )
                    
        except HTTPException:
            raise  # Re-raise validation errors
        except Exception as validation_exception:
            # If validation check fails for ANY reason, ALLOW the image through
            # We prioritize allowing CT scans over blocking photos (fail-open)
            logger.warning(
                f"⚠️ Photo detection check encountered an error, allowing image through: {validation_exception}. "
                f"This ensures legitimate CT scans are not blocked."
            )
            # Continue with analysis - don't block on validation errors
        
        logger.info(f"📁 File saved and validated successfully: {file.filename}")
        
        # Get ensemble model service
        try:
            ensemble_service = get_ensemble_service()
            
            if not ensemble_service.models_loaded:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Models not loaded. Please contact support."
                )
        except Exception as e:
            logger.error(f"❌ Failed to get ensemble model service: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Model service unavailable. Please contact support."
            )
        
        # Preprocess image
        try:
            logger.debug(f"🔄 Preprocessing image: {saved_file_path}")
            preprocessed_image = ensemble_service.preprocess_image(saved_file_path)
            logger.debug(f"✅ Image preprocessed. Shape: {preprocessed_image.shape}")
        except Exception as e:
            logger.error(f"❌ Image preprocessing failed: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to process image: {str(e)}"
            )
        
        # Run ensemble prediction
        try:
            logger.info(f"🔍 Running ensemble prediction on {file.filename}...")
            prediction_result = ensemble_service.predict_lung_scan(preprocessed_image)
            
            # ⭐ OUT-OF-DISTRIBUTION DETECTION - Check if image matches training data
            # This detects images that are too different from what the model was trained on
            import numpy as np
            
            ensemble_scores = np.array(prediction_result["ensemble_scores"])
            max_confidence = float(np.max(ensemble_scores))
            
            # Calculate prediction entropy (uncertainty measure)
            # High entropy = uncertain predictions = likely OOD
            probs = ensemble_scores[ensemble_scores > 1e-10]  # Avoid log(0)
            entropy = float(-np.sum(probs * np.log(probs + 1e-10)))
            max_entropy = np.log(len(ensemble_scores))  # Maximum possible entropy (uniform distribution)
            normalized_entropy = entropy / max_entropy
            
            # Check prediction spread (how uniform the predictions are)
            prediction_spread = float(np.std(ensemble_scores))  # Low std = uniform = uncertain
            
            # Check ensemble agreement (DenseNet vs ResNet)
            densenet_scores = np.array(prediction_result.get("densenet_scores", []))
            resnet_scores = np.array(prediction_result.get("resnet_scores", []))
            ensemble_disagreement = 0.0
            
            if len(densenet_scores) > 0 and len(resnet_scores) > 0 and len(densenet_scores) == len(resnet_scores):
                # Calculate how much the two models disagree
                densenet_pred = np.argmax(densenet_scores)
                resnet_pred = np.argmax(resnet_scores)
                
                # Disagreement: models predict different classes
                if densenet_pred != resnet_pred:
                    # Calculate how different their predictions are
                    ensemble_disagreement = float(np.mean(np.abs(densenet_scores - resnet_scores)))
            
            # OOD Detection Criteria
            ood_detected = False
            ood_reason = None
            
            # Criterion 1: Very low confidence (model is uncertain)
            # CT scans should have reasonable confidence (>0.4)
            if max_confidence < 0.40:
                ood_detected = True
                ood_reason = (
                    f"Low prediction confidence ({max_confidence:.1%}). "
                    f"The model is highly uncertain about this image, suggesting it may not be a CT scan "
                    f"similar to the training data."
                )
            
            # Criterion 2: High entropy (predictions are too uniform/uncertain)
            # Legitimate CT scans should have clear predictions (low entropy)
            elif normalized_entropy > 0.85:  # Very high uncertainty
                ood_detected = True
                ood_reason = (
                    f"High prediction uncertainty (entropy: {normalized_entropy:.1%}). "
                    f"The model cannot confidently classify this image, suggesting it does not match "
                    f"the CT scan characteristics the model was trained on."
                )
            
            # Criterion 3: Very uniform predictions (all classes have similar probabilities)
            # Legitimate CT scans should have a clear winner
            elif prediction_spread < 0.05 and max_confidence < 0.50:
                ood_detected = True
                ood_reason = (
                    f"Uniform predictions across all classes. The model cannot distinguish between "
                    f"classes, suggesting the image does not match CT scan training data."
                )
            
            # Criterion 4: Low confidence + high disagreement (models disagree significantly)
            elif max_confidence < 0.50 and ensemble_disagreement > 0.25:
                ood_detected = True
                ood_reason = (
                    f"High model disagreement ({ensemble_disagreement:.2f}) with low confidence. "
                    f"The models disagree significantly on this image, suggesting it may not be "
                    f"a CT scan from the training distribution."
                )
            
            # Log OOD metrics for debugging
            logger.info(
                f"🔍 OOD Detection metrics for {file.filename}: "
                f"max_confidence={max_confidence:.3f}, entropy={normalized_entropy:.3f}, "
                f"spread={prediction_spread:.3f}, disagreement={ensemble_disagreement:.3f}"
            )
            
            # Reject if OOD detected
            if ood_detected:
                # Clean up the file
                if file_path.exists():
                    try:
                        os.remove(file_path)
                        logger.warning(f"🧹 Rejected OOD image and cleaned up: {unique_filename}")
                    except Exception as cleanup_err:
                        logger.warning(f"⚠️ Failed to cleanup rejected file: {cleanup_err}")
                
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Please upload a valid CT scan image."
                )
            
            logger.info(
                f"✅ OOD check passed: {file.filename} - "
                f"confidence={max_confidence:.3f}, entropy={normalized_entropy:.3f} "
                f"(appears to match training distribution)"
            )
            
            # ⭐ MULTI-MODAL AI: Apply Clinical Risk Adjustment (Late Fusion)
            # Combine image predictions with clinical data for improved accuracy
            try:
                from app.services.clinical_risk_service import get_clinical_risk_service
                from app.services.ensemble_model_service import CLASS_LABELS
                
                clinical_service = get_clinical_risk_service()
                
                # Calculate clinical risk multipliers from patient data
                risk_multipliers = clinical_service.calculate_risk_multipliers(
                    age=patient.age if patient else None,
                    smoking_status=getattr(patient, 'smoking_status', None) if patient else None,
                    pack_years=getattr(patient, 'pack_years', None) if patient else None,
                    years_since_quit=getattr(patient, 'years_since_quit', None) if patient else None,
                    gender=patient.gender if patient else None,
                    symptoms=getattr(patient, 'symptoms', None) if patient else None,
                    family_history=getattr(patient, 'family_history_lung_cancer', None) if patient else None
                )
                
                # Apply clinical adjustment to ensemble scores (Late Fusion)
                original_scores = prediction_result["ensemble_scores"]
                adjusted_scores = clinical_service.apply_clinical_adjustment(
                    image_scores=original_scores,
                    risk_multipliers=risk_multipliers,
                    class_labels=CLASS_LABELS,
                    image_weight=0.7,  # 70% weight on image prediction
                    clinical_weight=0.3  # 30% weight on clinical adjustment
                )
                
                # Get new prediction from adjusted scores
                adjusted_index = int(np.argmax(adjusted_scores))
                adjusted_diagnosis = CLASS_LABELS[adjusted_index]
                adjusted_confidence = adjusted_scores[adjusted_index]
                
                # Log the clinical adjustment
                logger.info(
                    f"📊 Clinical adjustment applied: "
                    f"Original: {prediction_result['diagnosis']} ({prediction_result['confidence']:.3f}) → "
                    f"Adjusted: {adjusted_diagnosis} ({adjusted_confidence:.3f})"
                )
                
                # Update prediction result with clinically-adjusted scores
                prediction_result["diagnosis"] = adjusted_diagnosis
                prediction_result["confidence"] = adjusted_confidence
                prediction_result["all_scores"] = adjusted_scores
                prediction_result["ensemble_scores"] = adjusted_scores
                prediction_result["clinical_adjusted"] = True  # Flag indicating clinical data was used
                
                # Store original image-only scores for comparison
                prediction_result["image_only_scores"] = original_scores
                
            except Exception as clinical_error:
                # If clinical adjustment fails, use image-only prediction
                logger.warning(
                    f"⚠️ Clinical risk adjustment failed, using image-only prediction: {clinical_error}",
                    exc_info=True
                )
                prediction_result["clinical_adjusted"] = False
            
            # Map class scores to class_probabilities dict
            from app.services.ensemble_model_service import CLASS_LABELS
            class_probabilities = {
                CLASS_LABELS[i]: float(score) 
                for i, score in enumerate(prediction_result["all_scores"])
            }
            
            # Generate Grad-CAM visualization
            grad_cam_path = None
            try:
                from app.services.gradcam_service import get_gradcam_service
                logger.info(f"🎨 Generating Grad-CAM visualization...")
                
                gradcam_service = get_gradcam_service()
                grad_cam_output_path, heatmap = gradcam_service.generate_ensemble_gradcam(
                    image_path=saved_file_path,
                    densenet_model=ensemble_service.densenet_model,
                    resnet_model=ensemble_service.resnet_model,
                    preprocessed_image=preprocessed_image,
                    predicted_class=prediction_result["diagnosis"],
                    class_labels=CLASS_LABELS
                )
                
                # Convert absolute path to relative URL path for frontend
                filename = os.path.basename(grad_cam_output_path)
                grad_cam_path = f"/static/gradcam/{filename}"
                logger.info(f"✅ Grad-CAM visualization generated: {grad_cam_path}")
                
            except Exception as gradcam_error:
                logger.warning(f"⚠️ Grad-CAM generation failed: {gradcam_error}", exc_info=True)
                # Continue without Grad-CAM if generation fails
                grad_cam_path = None
            
            response = PredictionResponse(
                status="success",
                message="Prediction completed successfully",
                prediction=prediction_result["diagnosis"],  # Map diagnosis to prediction for frontend
                confidence=prediction_result["confidence"],
                all_scores=prediction_result["all_scores"],
                class_probabilities=class_probabilities,  # Dict mapping class names to probabilities
                ensemble_scores=prediction_result.get("ensemble_scores"),
                densenet_scores=prediction_result.get("densenet_scores"),
                resnet_scores=prediction_result.get("resnet_scores"),
                safety_threshold_triggered=prediction_result.get("safety_threshold_triggered"),
                adenocarcinoma_probability=prediction_result.get("adenocarcinoma_probability"),
                grad_cam_image_path=grad_cam_path,
                clinical_adjusted=prediction_result.get("clinical_adjusted", False)
            )
            
            logger.info(
                f"✅ Prediction complete for {file.filename}: "
                f"{prediction_result['diagnosis']} (confidence: {prediction_result['confidence']:.4f})"
            )
            
            # Generate AI analysis and recommendations (personalized with patient data)
            recommendations_data = None
            try:
                from app.services.recommendations_service import get_recommendations_service
                recommendations_service = get_recommendations_service()
                recommendations_data = recommendations_service.get_analysis_and_recommendations(
                    diagnosis=prediction_result["diagnosis"],
                    confidence=prediction_result["confidence"],
                    class_probabilities=class_probabilities,
                    patient=patient  # Pass patient data for personalized recommendations
                )
                logger.info(f"✅ Generated personalized AI analysis and recommendations for: {prediction_result['diagnosis']}")
            except Exception as rec_error:
                logger.warning(f"⚠️ Failed to generate recommendations: {rec_error}", exc_info=True)
                # Continue without recommendations if generation fails
            
            # Save scan to database with prediction results
            try:
                from app.services.ensemble_model_service import CLASS_LABELS as MODEL_CLASS_LABELS
                db_scan = CTScan(
                    patient_id=patient.id,
                    user_id=current_user.id,
                    filename=file.filename,
                    file_path=saved_file_path,
                    file_size=file_size,
                    model_used="DenseNet121 + ResNet50 Ensemble",
                    prediction=prediction_result["diagnosis"],
                    confidence=prediction_result["confidence"],
                    class_probabilities=class_probabilities,
                    grad_cam_image_path=grad_cam_path,
                    analysis_time=datetime.utcnow()
                )
                db.add(db_scan)
                db.commit()
                db.refresh(db_scan)
                
                logger.info(f"💾 Saved scan to database: ID={db_scan.id}, prediction={prediction_result['diagnosis']}")
                
                # Add scan_id to response for frontend
                response.scan_id = db_scan.id
                
            except Exception as db_error:
                logger.error(f"⚠️ Failed to save scan to database: {db_error}", exc_info=True)
                # Continue even if database save fails - prediction is still valid
            
            # Add recommendations to response
            if recommendations_data:
                response.recommendations = recommendations_data
            
            return response
            
        except Exception as e:
            logger.error(
                f"❌ Prediction failed for {file.filename}: {str(e)}",
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Prediction failed: {str(e)}"
            )
            
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error during prediction: {str(e)}", exc_info=True)
        # Clean up saved file if there was an error
        try:
            if file_path.exists():
                os.remove(file_path)
                logger.debug(f"🧹 Cleaned up file after error: {unique_filename}")
        except Exception as cleanup_error:
            logger.warning(f"⚠️ Failed to cleanup file: {cleanup_error}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during prediction."
        )


@router.get("/model-info")
async def get_model_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get information about the deployed ensemble model.
    
    Returns:
        Model information including configuration and status
    """
    try:
        ensemble_service = get_ensemble_service()
        model_info = ensemble_service.get_model_info()
        
        return {
            "status": "success",
            "model": model_info
        }
    except Exception as e:
        logger.error(f"❌ Failed to get model info: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve model information"
        )

