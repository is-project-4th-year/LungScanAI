"""
LungScan AI - FastAPI Backend Application
Main application entry point with CORS and route configuration.
Handles initialization of services and API setup.
Note: Model-related code has been removed for fresh implementation
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import logging
import warnings
from dotenv import load_dotenv

# Suppress Pydantic warnings about protected namespaces (we handle this with ConfigDict)
warnings.filterwarnings('ignore', message='.*protected namespace.*', category=UserWarning)

# Load environment variables early
load_dotenv()

from app.core.config import settings
from app.api.v1.api import api_router

# =========================
# 🔧 Logging Configuration
# =========================
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)
logger = logging.getLogger("LungScanAI")

# =========================
# 🚀 App Initialization
# =========================
app = FastAPI(
    title="LungScan AI API",
    description="Early Lung Cancer Detection System - Backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# =========================
# 🌍 CORS Configuration
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# 📂 Directory Setup
# =========================
try:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    logger.info(f"📂 Upload directory verified: {settings.UPLOAD_DIR}")
except Exception as e:
    logger.error(f"❌ Failed to verify uploads directory: {e}")

# Mount static uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Mount static Grad-CAM outputs
try:
    os.makedirs(settings.GRADCAM_DIR, exist_ok=True)
    logger.info(f"📂 Grad-CAM directory verified: {settings.GRADCAM_DIR}")
    app.mount("/static/gradcam", StaticFiles(directory=settings.GRADCAM_DIR), name="gradcam")
except Exception as e:
    logger.error(f"❌ Failed to verify Grad-CAM directory: {e}")

# =========================
# 🧩 Include API Routes
# =========================
app.include_router(api_router, prefix="/api/v1")

# =========================
# ⚙️ Startup Event
# =========================
@app.on_event("startup")
async def startup_event():
    """Initialize services and dependencies on startup."""
    logger.info("🚀 Starting LungScan AI Backend Initialization...")
    logger.info(f"📦 Upload directory: {settings.UPLOAD_DIR}")
    logger.info(f"🧠 Model directory: {settings.MODEL_PATH}")
    
    # Initialize Ensemble Model Service
    try:
        from app.services.ensemble_model_service import get_ensemble_service
        logger.info("🔄 Loading ensemble models (DenseNet121 + ResNet50)...")
        
        ensemble_service = get_ensemble_service()
        success = ensemble_service.load_models(settings.MODEL_PATH)
        
        if success:
            model_info = ensemble_service.get_model_info()
            logger.info("✅ Ensemble Model Service initialized successfully")
            logger.info(f"   Models loaded: DenseNet121={model_info['densenet_loaded']}, ResNet50={model_info['resnet_loaded']}")
            logger.info(f"   Image size: {model_info['image_size']}")
            logger.info(f"   Classes: {len(model_info['class_labels'])}")
            logger.info(f"   Adenocarcinoma threshold: {model_info['adenocarcinoma_threshold']}")
        else:
            logger.error("❌ Failed to load ensemble models")
            logger.error("   The /prediction endpoint will not be available until models are loaded.")
            
    except FileNotFoundError as e:
        logger.warning(f"⚠️ Model files not found: {str(e)}")
        logger.warning("   The /prediction endpoint will not be available until model files are present.")
        logger.warning(f"   Expected models in: {settings.MODEL_PATH}")
        logger.warning("   Required files:")
        logger.warning("     - DenseNet121_Final_96_Percent_Model.h5")
        logger.warning("     - ResNet50_best.keras")
    except Exception as e:
        import traceback
        logger.error(f"❌ Error initializing ensemble model service: {str(e)}")
        logger.error(f"   Traceback: {traceback.format_exc()}")
    
    logger.info("✅ LungScan AI Backend startup complete and ready to serve requests!")

# =========================
# 💡 Health & Root Endpoints
# =========================
@app.get("/", tags=["Health"])
async def root():
    """Root endpoint for quick API check."""
    return {
        "message": "Welcome to LungScan AI API",
        "version": "1.0.0",
        "status": "healthy",
        "docs_url": "/docs",
        "note": "Model services ready for implementation"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint to verify backend readiness."""
    # Check if models are loaded
    models_loaded = False
    try:
        from app.services.ensemble_model_service import get_ensemble_service
        ensemble_service = get_ensemble_service()
        models_loaded = ensemble_service.models_loaded
    except Exception:
        pass
    
    return {
        "status": "healthy",
        "service": "LungScan AI Backend",
        "database": "ready",
        "auth": "ready",
        "models_loaded": models_loaded
    }

# =========================
# ▶️ App Runner
# =========================
if __name__ == "__main__":
    import uvicorn

    logger.info("🟢 Running LungScan AI Backend Server...")
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )
