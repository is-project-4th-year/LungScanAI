"""
API router - combines all endpoint routers
"""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, patients, upload, analyze, results, metrics, prediction, gradcam, reminders

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(patients.router, prefix="/patients", tags=["patients"])
api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(analyze.router, prefix="/analyze", tags=["analyze"])
api_router.include_router(results.router, prefix="/results", tags=["results"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
api_router.include_router(prediction.router, prefix="/prediction", tags=["prediction"])
api_router.include_router(gradcam.router, prefix="/gradcam", tags=["gradcam"])
api_router.include_router(reminders.router, prefix="/reminders", tags=["reminders"])

# Ensemble model prediction endpoint:
# - /prediction/predict - Main prediction endpoint using DenseNet121 + ResNet50 ensemble (includes Grad-CAM)
# - /prediction/model-info - Get model information

# Grad-CAM endpoints:
# - POST /gradcam/{scan_id} - Generate Grad-CAM visualization for a scan
# - GET /gradcam/{scan_id} - Get existing Grad-CAM visualization

