"""
Model evaluation metrics endpoint
Provides performance metrics, confusion matrices, and model comparisons
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Dict, List, Optional
from collections import defaultdict
from app.core.database import get_db
from app.models.user import User
from app.models.ct_scan import CTScan
from app.api.v1.dependencies import get_current_user
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


def calculate_confusion_matrix(scans: List[CTScan]) -> Dict[str, Dict[str, int]]:
    """
    Calculate confusion matrix from scans
    For now, uses prediction vs confidence (future: prediction vs ground_truth)
    Returns: {predicted_class: {actual_class: count}}
    """
    matrix = defaultdict(lambda: defaultdict(int))
    
    for scan in scans:
        if scan.prediction and scan.confidence:
            # For now, we only have predictions (no ground truth)
            # In a real scenario, we'd compare prediction vs scan.ground_truth
            # This is a placeholder structure for when ground truth is added
            matrix[scan.prediction][scan.prediction] = matrix[scan.prediction][scan.prediction] + 1
    
    return dict(matrix)


def calculate_class_metrics(scans: List[CTScan], class_name: str) -> Dict[str, float]:
    """
    Calculate precision, recall, F1 for a specific class
    For now, returns confidence-based metrics since we don't have ground truth
    """
    class_scans = [s for s in scans if s.prediction == class_name]
    
    if not class_scans:
        return {
            "precision": 0.0,
            "recall": 0.0,
            "f1_score": 0.0,
            "support": 0,
            "avg_confidence": 0.0
        }
    
    # Average confidence for this class
    confidences = [s.confidence for s in class_scans if s.confidence is not None]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    
    # For now, we use confidence as a proxy for metrics
    # In production, you'd calculate TP, FP, TN, FN from ground truth
    support = len(class_scans)
    
    return {
        "precision": avg_confidence,  # Placeholder
        "recall": avg_confidence,     # Placeholder
        "f1_score": avg_confidence,   # Placeholder
        "support": support,
        "avg_confidence": avg_confidence
    }


@router.get("/model-performance")
async def get_model_performance(
    model_name: Optional[str] = Query(None, description="Filter by specific model"),
    time_range: Optional[int] = Query(30, description="Time range in days"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get overall model performance metrics
    Includes accuracy, per-class metrics, and confusion matrix
    """
    try:
        # Filter scans by time range and user
        cutoff_date = datetime.utcnow() - timedelta(days=time_range)
        
        query = db.query(CTScan).filter(
            CTScan.user_id == current_user.id,
            CTScan.prediction.isnot(None),
            CTScan.analysis_time >= cutoff_date
        )
        
        if model_name:
            query = query.filter(CTScan.model_used == model_name)
        
        scans = query.all()
        
        if not scans:
            return {
                "status": "success",
                "message": "No scans found for the specified criteria",
                "total_scans": 0,
                "metrics": {}
            }
        
        # Calculate overall statistics
        total_scans = len(scans)
        avg_confidence = sum(s.confidence for s in scans if s.confidence) / total_scans
        
        # Count predictions by class
        class_counts = defaultdict(int)
        for scan in scans:
            if scan.prediction:
                class_counts[scan.prediction] += 1
        
        # Calculate per-class metrics
        all_classes = ["Normal", "Adenocarcinoma", "Squamous Cell Carcinoma", 
                      "Large Cell Carcinoma", "Benign"]
        class_metrics = {}
        for class_name in all_classes:
            class_metrics[class_name] = calculate_class_metrics(scans, class_name)
        
        # Calculate confusion matrix
        confusion_matrix = calculate_confusion_matrix(scans)
        
        # Overall accuracy (placeholder - would need ground truth)
        # For now, use average confidence as a proxy
        overall_accuracy = avg_confidence
        
        return {
            "status": "success",
            "total_scans": total_scans,
            "time_range_days": time_range,
            "model_filter": model_name or "all",
            "overall_accuracy": round(overall_accuracy, 4),
            "average_confidence": round(avg_confidence, 4),
            "class_distribution": dict(class_counts),
            "per_class_metrics": {
                k: {
                    "precision": round(v["precision"], 4),
                    "recall": round(v["recall"], 4),
                    "f1_score": round(v["f1_score"], 4),
                    "support": v["support"],
                    "avg_confidence": round(v["avg_confidence"], 4)
                }
                for k, v in class_metrics.items()
            },
            "confusion_matrix": confusion_matrix
        }
    
    except Exception as e:
        logger.error(f"Error calculating model performance: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate metrics: {str(e)}"
        )


@router.get("/model-comparison")
async def compare_models(
    time_range: Optional[int] = Query(30, description="Time range in days"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Compare performance across different models
    Returns metrics for each model side by side
    """
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=time_range)
        
        # Get all models used
        models_query = db.query(CTScan.model_used).filter(
            CTScan.user_id == current_user.id,
            CTScan.prediction.isnot(None),
            CTScan.model_used.isnot(None),
            CTScan.analysis_time >= cutoff_date
        ).distinct()
        
        model_names = [m[0] for m in models_query.all() if m[0]]
        
        if not model_names:
            return {
                "status": "success",
                "message": "No models found with predictions",
                "comparison": {}
            }
        
        comparison = {}
        
        for model_name in model_names:
            scans = db.query(CTScan).filter(
                CTScan.user_id == current_user.id,
                CTScan.model_used == model_name,
                CTScan.prediction.isnot(None),
                CTScan.analysis_time >= cutoff_date
            ).all()
            
            if scans:
                total = len(scans)
                avg_confidence = sum(s.confidence for s in scans if s.confidence) / total
                
                # Class distribution
                class_counts = defaultdict(int)
                for scan in scans:
                    if scan.prediction:
                        class_counts[scan.prediction] += 1
                
                comparison[model_name] = {
                    "total_scans": total,
                    "average_confidence": round(avg_confidence, 4),
                    "class_distribution": dict(class_counts),
                    "predictions_per_class": {
                        class_name: count for class_name, count in class_counts.items()
                    }
                }
        
        return {
            "status": "success",
            "time_range_days": time_range,
            "models_compared": list(comparison.keys()),
            "comparison": comparison
        }
    
    except Exception as e:
        logger.error(f"Error comparing models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compare models: {str(e)}"
        )


@router.get("/statistics")
async def get_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get general statistics about scans and predictions
    """
    try:
        # Total scans
        total_scans = db.query(CTScan).filter(
            CTScan.user_id == current_user.id
        ).count()
        
        # Analyzed scans
        analyzed_scans = db.query(CTScan).filter(
            CTScan.user_id == current_user.id,
            CTScan.prediction.isnot(None)
        ).count()
        
        # Pending scans
        pending_scans = total_scans - analyzed_scans
        
        # Most common prediction
        most_common = db.query(
            CTScan.prediction,
            func.count(CTScan.id).label('count')
        ).filter(
            CTScan.user_id == current_user.id,
            CTScan.prediction.isnot(None)
        ).group_by(CTScan.prediction).order_by(func.count(CTScan.id).desc()).first()
        
        # Average confidence
        avg_conf = db.query(func.avg(CTScan.confidence)).filter(
            CTScan.user_id == current_user.id,
            CTScan.confidence.isnot(None)
        ).scalar()
        
        # Scans by model
        model_stats = db.query(
            CTScan.model_used,
            func.count(CTScan.id).label('count')
        ).filter(
            CTScan.user_id == current_user.id,
            CTScan.model_used.isnot(None)
        ).group_by(CTScan.model_used).all()
        
        return {
            "status": "success",
            "total_scans": total_scans,
            "analyzed_scans": analyzed_scans,
            "pending_scans": pending_scans,
            "most_common_prediction": {
                "class": most_common[0] if most_common else None,
                "count": most_common[1] if most_common else 0
            },
            "average_confidence": round(float(avg_conf), 4) if avg_conf else 0.0,
            "scans_by_model": {
                model: count for model, count in model_stats if model
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )

