"""
Test script to diagnose preprocessing and model prediction issues.
Run this to test different preprocessing methods and see which works best.
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.services.model_service import model_service
from app.core.config import settings
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_preprocessing(image_path: str):
    """Test different preprocessing methods on an image."""
    
    if not os.path.exists(image_path):
        logger.error(f"Image not found: {image_path}")
        return
    
    logger.info(f"Testing preprocessing on: {image_path}")
    logger.info(f"Current setting: USE_IMAGENET_NORMALIZATION = {settings.USE_IMAGENET_NORMALIZATION}")
    
    # Ensure models are loaded
    model_service.ensure_models_loaded()
    
    if not model_service.models:
        logger.error("No models loaded!")
        return
    
    model_name = list(model_service.models.keys())[0]
    model = model_service.models[model_name]
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Model: {model_name}")
    logger.info(f"Input shape: {model.input_shape}")
    logger.info(f"Output shape: {model.output_shape}")
    logger.info(f"{'='*60}\n")
    
    # Test with ImageNet normalization
    logger.info("Testing with ImageNet normalization (True)...")
    try:
        img_array_imagenet = model_service._preprocess_image(image_path, use_imagenet_norm=True)
        logger.info(f"  ImageNet preprocessed shape: {img_array_imagenet.shape}")
        logger.info(f"  ImageNet value range: [{img_array_imagenet.min():.3f}, {img_array_imagenet.max():.3f}]")
        logger.info(f"  ImageNet mean: {img_array_imagenet.mean():.3f}, std: {img_array_imagenet.std():.3f}")
        
        predictions_imagenet = model.predict(img_array_imagenet, verbose=0)
        probs_imagenet = predictions_imagenet[0]
        pred_idx_imagenet = int(np.argmax(probs_imagenet))
        confidence_imagenet = float(probs_imagenet[pred_idx_imagenet])
        predicted_class_imagenet = model_service.class_names[pred_idx_imagenet] if pred_idx_imagenet < len(model_service.class_names) else f"Class_{pred_idx_imagenet}"
        
        logger.info(f"  Prediction: {predicted_class_imagenet} (confidence: {confidence_imagenet:.4f})")
        logger.info(f"  All probabilities:")
        for i, prob in enumerate(probs_imagenet):
            class_name = model_service.class_names[i] if i < len(model_service.class_names) else f"Class_{i}"
            logger.info(f"    {class_name}: {prob:.4f}")
    except Exception as e:
        logger.error(f"  Error with ImageNet normalization: {e}")
    
    logger.info("\n" + "-"*60 + "\n")
    
    # Test with simple normalization
    logger.info("Testing with simple 0-1 normalization (False)...")
    try:
        img_array_simple = model_service._preprocess_image(image_path, use_imagenet_norm=False)
        logger.info(f"  Simple preprocessed shape: {img_array_simple.shape}")
        logger.info(f"  Simple value range: [{img_array_simple.min():.3f}, {img_array_simple.max():.3f}]")
        logger.info(f"  Simple mean: {img_array_simple.mean():.3f}, std: {img_array_simple.std():.3f}")
        
        predictions_simple = model.predict(img_array_simple, verbose=0)
        probs_simple = predictions_simple[0]
        pred_idx_simple = int(np.argmax(probs_simple))
        confidence_simple = float(probs_simple[pred_idx_simple])
        predicted_class_simple = model_service.class_names[pred_idx_simple] if pred_idx_simple < len(model_service.class_names) else f"Class_{pred_idx_simple}"
        
        logger.info(f"  Prediction: {predicted_class_simple} (confidence: {confidence_simple:.4f})")
        logger.info(f"  All probabilities:")
        for i, prob in enumerate(probs_simple):
            class_name = model_service.class_names[i] if i < len(model_service.class_names) else f"Class_{i}"
            logger.info(f"    {class_name}: {prob:.4f}")
    except Exception as e:
        logger.error(f"  Error with simple normalization: {e}")
    
    logger.info("\n" + "="*60)
    logger.info("RECOMMENDATION:")
    logger.info("Compare the predictions above. The method with:")
    logger.info("  1. Higher confidence for the predicted class")
    logger.info("  2. More distinct probability distribution")
    logger.info("  3. Predictions that match expected results")
    logger.info("...is likely the correct preprocessing method.")
    logger.info("="*60)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_preprocessing.py <path_to_image>")
        print("\nExample:")
        print("  python test_preprocessing.py ../uploads/test_scan.jpg")
        print("\nTo find uploaded images:")
        print("  ls -la ../uploads/")
        print("  ls -la uploads/")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Try to resolve relative paths
    if not os.path.isabs(image_path):
        # Try relative to backend directory
        backend_dir = Path(__file__).parent
        possible_paths = [
            image_path,
            backend_dir / image_path,
            backend_dir.parent / image_path,
            backend_dir / "uploads" / Path(image_path).name,
            backend_dir.parent / "uploads" / Path(image_path).name,
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                image_path = str(path)
                logger.info(f"Found image at: {image_path}")
                break
        else:
            logger.error(f"Image not found: {sys.argv[1]}")
            logger.error("\nTried the following paths:")
            for path in possible_paths:
                logger.error(f"  - {path}")
            logger.error("\nPlease provide the full path to an uploaded image.")
            logger.error("You can find uploaded images in:")
            logger.error("  - backend/uploads/")
            logger.error("  - uploads/ (project root)")
            sys.exit(1)
    
    test_preprocessing(image_path)

