"""
Analysis endpoint for CT scans
Note: Model prediction functionality has been removed
This endpoint is kept for future model implementation
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.ct_scan import CTScan
from app.api.v1.dependencies import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("")
async def analyze_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Analyze a CT scan (placeholder for future model implementation)
    
    Args:
        scan_id: ID of the scan to analyze
        db: Database session
        current_user: Authenticated user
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
    
    # TODO: Implement model prediction here
    return {
        "status": "error",
        "message": "Model prediction is not yet implemented. Please implement your model service."
    }


@router.get("/models")
async def get_available_models():
    """
    Get list of available ML models (for frontend compatibility)
    Returns the ensemble model (DenseNet121 + ResNet50)
    """
    try:
        # Check if ensemble model is available
        from app.services.ensemble_model_service import get_ensemble_service
        ensemble_service = get_ensemble_service()
        
        models = []
        
        if ensemble_service.models_loaded:
            # Return ensemble model name for frontend
            # Include "DenseNet121" in name so frontend routes to prediction endpoint
            models = ["DenseNet121 + ResNet50 Ensemble"]
        else:
            logger.warning("Ensemble models not loaded")
        
        return {
            "status": "success",
            "models": models,
            "default_model": models[0] if models else None
        }
    except Exception as e:
        logger.error(f"Error retrieving models: {str(e)}", exc_info=True)
        # Return empty list instead of error to prevent frontend breaking
        return {
            "status": "success",
            "models": [],
            "default_model": None
        }
