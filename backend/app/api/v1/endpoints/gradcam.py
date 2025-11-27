"""
Grad-CAM endpoint for generating visualization heatmaps
Generates Grad-CAM visualizations for ensemble model predictions
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.ct_scan import CTScan
from app.api.v1.dependencies import get_current_user
from app.services.ensemble_model_service import get_ensemble_service, CLASS_LABELS
from app.services.gradcam_service import get_gradcam_service
import os
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/{scan_id}")
async def generate_gradcam(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate Grad-CAM visualization for a specific scan
    
    Args:
        scan_id: ID of the scan to generate Grad-CAM for
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        JSON response with Grad-CAM image path
    """
    # Get scan record
    scan = db.query(CTScan).filter(
        CTScan.id == scan_id,
        CTScan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found"
        )
    
    # Check if file exists
    if not os.path.exists(scan.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan file not found"
        )
    
    # Check if scan has been analyzed
    if not scan.prediction:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scan must be analyzed before generating Grad-CAM"
        )
    
    try:
        # Get ensemble model service
        ensemble_service = get_ensemble_service()
        
        if not ensemble_service.models_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Models not loaded. Please contact support."
            )
        
        # Preprocess image
        preprocessed_image = ensemble_service.preprocess_image(scan.file_path)
        
        # Generate Grad-CAM
        gradcam_service = get_gradcam_service()
        grad_cam_output_path, heatmap = gradcam_service.generate_ensemble_gradcam(
            image_path=scan.file_path,
            densenet_model=ensemble_service.densenet_model,
            resnet_model=ensemble_service.resnet_model,
            preprocessed_image=preprocessed_image,
            predicted_class=scan.prediction,
            class_labels=CLASS_LABELS
        )
        
        # Convert to relative URL path
        filename = os.path.basename(grad_cam_output_path)
        grad_cam_url = f"/static/gradcam/{filename}"
        
        # Update scan record
        scan.grad_cam_image_path = grad_cam_url
        db.commit()
        
        return {
            "status": "success",
            "message": "Grad-CAM visualization generated successfully",
            "scan_id": scan.id,
            "grad_cam_image_path": grad_cam_url,
            "grad_cam_image_url": f"http://localhost:{settings.PORT}{grad_cam_url}" if settings.PORT else grad_cam_url
        }
    
    except Exception as e:
        logger.error(f"❌ Error generating Grad-CAM: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Grad-CAM generation failed: {str(e)}"
        )


@router.get("/{scan_id}")
async def get_gradcam(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get existing Grad-CAM visualization for a scan
    
    Args:
        scan_id: ID of the scan
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        JSON response with Grad-CAM image path if exists
    """
    # Get scan record
    scan = db.query(CTScan).filter(
        CTScan.id == scan_id,
        CTScan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found"
        )
    
    if not scan.grad_cam_image_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grad-CAM visualization not found for this scan. Please generate it first using POST /gradcam/{scan_id}"
        )
    
    return {
        "status": "success",
        "scan_id": scan.id,
        "grad_cam_image_path": scan.grad_cam_image_path,
        "grad_cam_image_url": f"http://localhost:{settings.PORT}{scan.grad_cam_image_path}" if settings.PORT else scan.grad_cam_image_path
    }

