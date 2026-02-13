"""
Ensemble Model Service for Lung Cancer Diagnosis
Combines DenseNet121 and ResNet50 models with safety threshold for Adenocarcinoma
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from pathlib import Path
import logging
from typing import Dict, Tuple, Optional
import os

logger = logging.getLogger(__name__)

# Class labels (order matters - must match model output indices)
CLASS_LABELS = ['adenocarcinoma', 'large.cell.carcinoma', 'normal', 'squamous.cell.carcinoma']

# Adenocarcinoma index (for safety threshold)
ADENOCARCINOMA_INDEX = 0

# Safety threshold for Adenocarcinoma diagnosis
ADENOCARCINOMA_THRESHOLD = 0.25

# Image dimensions expected by models
IMAGE_SIZE = (224, 224)


class EnsembleModelService:
    """
    Service for ensemble lung cancer diagnosis using DenseNet121 and ResNet50
    """
    
    def __init__(self):
        """Initialize the ensemble model service"""
        self.densenet_model: Optional[tf.keras.Model] = None
        self.resnet_model: Optional[tf.keras.Model] = None
        self.models_loaded = False
        self.model_path = None
        
    def load_models(self, model_path: str) -> bool:
        """
        Load both DenseNet121 and ResNet50 models from disk
        
        Args:
            model_path: Path to directory containing model files
            
        Returns:
            True if both models loaded successfully, False otherwise
        """
        try:
            self.model_path = Path(model_path)
            
            if not self.model_path.exists():
                logger.error(f"Model directory not found: {model_path}")
                return False
            
            # Load DenseNet121 model (.h5 format)
            densenet_path = self.model_path / "DenseNet121_Final_96_Percent_Model.h5"
            if not densenet_path.exists():
                logger.error(f"DenseNet121 model not found: {densenet_path}")
                return False
            
            logger.info(f"🔄 Loading DenseNet121 model from: {densenet_path}")
            self.densenet_model = tf.keras.models.load_model(str(densenet_path), compile=False)
            logger.info(f"✅ DenseNet121 model loaded successfully")
            logger.info(f"   Input shape: {self.densenet_model.input_shape}")
            logger.info(f"   Output shape: {self.densenet_model.output_shape}")
            
            # Load ResNet50 model (.keras format)
            resnet_path = self.model_path / "ResNet50_best.keras"
            if not resnet_path.exists():
                logger.error(f"ResNet50 model not found: {resnet_path}")
                return False
            
            logger.info(f"🔄 Loading ResNet50 model from: {resnet_path}")
            self.resnet_model = tf.keras.models.load_model(str(resnet_path), compile=False)
            logger.info(f"✅ ResNet50 model loaded successfully")
            logger.info(f"   Input shape: {self.resnet_model.input_shape}")
            logger.info(f"   Output shape: {self.resnet_model.output_shape}")
            
            # Verify both models have correct output dimensions
            densenet_output = self.densenet_model.output_shape[-1]
            resnet_output = self.resnet_model.output_shape[-1]
            
            if densenet_output != len(CLASS_LABELS):
                logger.warning(
                    f"DenseNet121 output dimension ({densenet_output}) doesn't match "
                    f"expected classes ({len(CLASS_LABELS)})"
                )
            
            if resnet_output != len(CLASS_LABELS):
                logger.warning(
                    f"ResNet50 output dimension ({resnet_output}) doesn't match "
                    f"expected classes ({len(CLASS_LABELS)})"
                )
            
            self.models_loaded = True
            logger.info("✅ Both models loaded and ready for inference")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading models: {str(e)}", exc_info=True)
            self.models_loaded = False
            return False
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for model input
        
        Supports standard image formats (PNG, JPG, JPEG) and DICOM files.
        All images are converted to 224x224 RGB format, scaled 0-1.
        
        Args:
            image_path: Path to image file (PNG, JPG, DICOM, etc.)
            
        Returns:
            Preprocessed image array with shape (1, 224, 224, 3), values scaled 0-1
        """
        try:
            path = Path(image_path)
            file_ext = path.suffix.lower()
            
            # Handle DICOM files
            if file_ext in ['.dcm', '.dicom']:
                try:
                    import pydicom
                    from PIL import Image
                    
                    # Read DICOM file
                    ds = pydicom.dcmread(str(path))
                    
                    # Get pixel array
                    pixel_array = ds.pixel_array
                    
                    # Normalize pixel values to 0-255 range
                    pixel_array = pixel_array.astype(np.float32)
                    pixel_min = pixel_array.min()
                    pixel_max = pixel_array.max()
                    
                    if pixel_max > pixel_min:
                        pixel_array = ((pixel_array - pixel_min) / (pixel_max - pixel_min)) * 255.0
                    else:
                        pixel_array = np.zeros_like(pixel_array)
                    
                    pixel_array = np.clip(pixel_array, 0, 255).astype(np.uint8)
                    
                    # Convert to PIL Image for easy resizing
                    if len(pixel_array.shape) == 2:
                        # Grayscale
                        pil_image = Image.fromarray(pixel_array, mode='L')
                    else:
                        # Already multi-channel (rare)
                        pil_image = Image.fromarray(pixel_array)
                    
                    # Convert to RGB
                    pil_image = pil_image.convert('RGB')
                    
                    # Resize to 224x224
                    pil_image = pil_image.resize(IMAGE_SIZE, Image.BILINEAR)
                    
                    # Convert to numpy array and normalize to 0-1
                    image_array = np.array(pil_image, dtype=np.float32) / 255.0
                    
                    # Add batch dimension
                    image_array = np.expand_dims(image_array, axis=0)
                    
                    return image_array
                    
                except ImportError:
                    logger.error(
                        "pydicom or PIL not installed. Install with: pip install pydicom Pillow"
                    )
                    raise ValueError(
                        "DICOM files require pydicom and Pillow libraries. "
                        "Install with: pip install pydicom Pillow"
                    )
                except Exception as e:
                    logger.error(f"Error processing DICOM file {image_path}: {str(e)}", exc_info=True)
                    raise
            
            # Handle standard image formats (PNG, JPG, JPEG)
            # Read and decode image using TensorFlow
            image = tf.io.read_file(image_path)
            image = tf.image.decode_image(image, channels=3, expand_animations=False)
            
            # Resize to 224x224
            image = tf.image.resize(image, IMAGE_SIZE, method='bilinear')
            
            # Ensure RGB (3 channels)
            if image.shape[-1] == 1:
                # Convert grayscale to RGB
                image = tf.image.grayscale_to_rgb(image)
            elif image.shape[-1] == 4:
                # Remove alpha channel if present
                image = image[:, :, :3]
            
            # Scale to 0-1 range (required by user specification)
            image = tf.cast(image, tf.float32) / 255.0
            
            # Add batch dimension: (224, 224, 3) -> (1, 224, 224, 3)
            image = tf.expand_dims(image, axis=0)
            
            return image.numpy()
            
        except Exception as e:
            logger.error(f"Error preprocessing image {image_path}: {str(e)}", exc_info=True)
            raise
    
    def predict_lung_scan(self, image_data: np.ndarray) -> Dict[str, any]:
        """
        Run ensemble prediction on preprocessed image
        
        Args:
            image_data: Preprocessed image array with shape (1, 224, 224, 3), values 0-1
            
        Returns:
            Dictionary with:
                - diagnosis: str - Final diagnosis label
                - confidence: float - Confidence score (0-1)
                - all_scores: list[float] - All class probabilities
                - ensemble_scores: list[float] - Ensemble (averaged) probabilities
                - densenet_scores: list[float] - DenseNet121 probabilities
                - resnet_scores: list[float] - ResNet50 probabilities
        """
        if not self.models_loaded:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        
        if image_data.shape != (1, 224, 224, 3):
            raise ValueError(
                f"Invalid image shape: {image_data.shape}. Expected (1, 224, 224, 3)"
            )
        
        # Generate predictions from both models (non-mutating, read-only)
        logger.debug("Running DenseNet121 prediction...")
        densenet_pred = self.densenet_model.predict(image_data, verbose=0)
        densenet_scores = densenet_pred[0].tolist()  # Convert to list of floats
        
        logger.debug("Running ResNet50 prediction...")
        resnet_pred = self.resnet_model.predict(image_data, verbose=0)
        resnet_scores = resnet_pred[0].tolist()  # Convert to list of floats
        
        # Calculate Soft Vote Ensemble Score (average of both softmax outputs)
        ensemble_scores = np.mean([densenet_scores, resnet_scores], axis=0).tolist()
        
        # Get the predicted class using argmax (highest probability)
        predicted_index = int(np.argmax(ensemble_scores))
        diagnosis = CLASS_LABELS[predicted_index]
        confidence = ensemble_scores[predicted_index]
        
        # Apply Diagnostic Safety Net (only if adenocarcinoma is already the top prediction)
        # This prevents false positives while still catching high-risk cases
        adenocarcinoma_prob = ensemble_scores[ADENOCARCINOMA_INDEX]
        safety_threshold_triggered = False
        
        # Only trigger safety threshold if:
        # 1. Adenocarcinoma is already the predicted class (highest probability), AND
        # 2. Its probability is >= threshold
        # OR
        # 3. Adenocarcinoma probability is very high (>0.5) regardless of other classes
        if predicted_index == ADENOCARCINOMA_INDEX and adenocarcinoma_prob >= ADENOCARCINOMA_THRESHOLD:
            # Adenocarcinoma is already the top prediction and meets threshold
            safety_threshold_triggered = True
            logger.info(
                f"✅ Safety threshold confirmed: Adenocarcinoma is top prediction "
                f"(probability: {adenocarcinoma_prob:.4f}, threshold: {ADENOCARCINOMA_THRESHOLD})"
            )
        elif adenocarcinoma_prob > 0.5:
            # Very high adenocarcinoma probability - override regardless of other classes
            diagnosis = CLASS_LABELS[ADENOCARCINOMA_INDEX]
            confidence = adenocarcinoma_prob
            safety_threshold_triggered = True
            logger.warning(
                f"⚠️  Safety threshold triggered: Very high Adenocarcinoma probability "
                f"({adenocarcinoma_prob:.4f} > 0.5). Overriding prediction to Adenocarcinoma."
            )
        else:
            # Use the argmax prediction (normal case)
            logger.debug(
                f"📊 Using argmax prediction: {diagnosis} (confidence: {confidence:.4f}). "
                f"Adenocarcinoma prob: {adenocarcinoma_prob:.4f}"
            )
        
        logger.info(f"📊 Final diagnosis: {diagnosis} (confidence: {confidence:.4f})")
        logger.info(f"   All class probabilities:")
        for i, (label, score) in enumerate(zip(CLASS_LABELS, ensemble_scores)):
            marker = " ← SELECTED" if i == predicted_index else ""
            logger.info(f"     {label}: {score:.4f}{marker}")
        logger.debug(f"   DenseNet121 scores: {[f'{s:.4f}' for s in densenet_scores]}")
        logger.debug(f"   ResNet50 scores: {[f'{s:.4f}' for s in resnet_scores]}")
        
        return {
            "diagnosis": diagnosis,
            "confidence": float(confidence),
            "all_scores": ensemble_scores,  # Main ensemble scores (for compatibility)
            "ensemble_scores": ensemble_scores,
            "densenet_scores": densenet_scores,
            "resnet_scores": resnet_scores,
            "safety_threshold_triggered": safety_threshold_triggered,
            "adenocarcinoma_probability": float(adenocarcinoma_prob)
        }
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about loaded models
        
        Returns:
            Dictionary with model information
        """
        info = {
            "models_loaded": self.models_loaded,
            "densenet_loaded": self.densenet_model is not None,
            "resnet_loaded": self.resnet_model is not None,
            "image_size": IMAGE_SIZE,
            "class_labels": CLASS_LABELS,
            "adenocarcinoma_threshold": ADENOCARCINOMA_THRESHOLD,
            "adenocarcinoma_index": ADENOCARCINOMA_INDEX
        }
        
        if self.densenet_model:
            info["densenet_input_shape"] = self.densenet_model.input_shape
            info["densenet_output_shape"] = self.densenet_model.output_shape
        
        if self.resnet_model:
            info["resnet_input_shape"] = self.resnet_model.input_shape
            info["resnet_output_shape"] = self.resnet_model.output_shape
        
        return info


# Global service instance
_ensemble_service: Optional[EnsembleModelService] = None


def get_ensemble_service() -> EnsembleModelService:
    """
    Get or create the global ensemble model service instance
    
    Returns:
        EnsembleModelService instance
    """
    global _ensemble_service
    if _ensemble_service is None:
        _ensemble_service = EnsembleModelService()
    return _ensemble_service

