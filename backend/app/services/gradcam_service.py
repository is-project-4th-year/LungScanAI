"""
Grad-CAM (Gradient-weighted Class Activation Mapping) Service
Generates heatmap visualizations showing which regions of the CT scan
the ensemble model focuses on when making cancer predictions.
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from PIL import Image
import os
import logging
from pathlib import Path
from typing import Tuple, Optional, List
import uuid

logger = logging.getLogger(__name__)

# Try to import OpenCV (optional - has fallback)
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


class GradCAMService:
    """Service for generating Grad-CAM visualizations for ensemble models"""
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize Grad-CAM service
        
        Args:
            output_dir: Directory to save Grad-CAM images (uses settings if None)
        """
        from app.core.config import settings
        self.output_dir = Path(output_dir or settings.GRADCAM_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"📁 Grad-CAM output directory: {self.output_dir}")
    
    def make_gradcam_heatmap(
        self,
        img_array: np.ndarray,
        model: tf.keras.Model,
        last_conv_layer_name: Optional[str] = None,
        pred_index: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate Grad-CAM heatmap for an image using a single model
        
        Args:
            img_array: Preprocessed image array (1, H, W, 3), values 0-1
            model: Keras model
            last_conv_layer_name: Name of last convolutional layer (auto-detect if None)
            pred_index: Class index to generate heatmap for (uses predicted class if None)
            
        Returns:
            Heatmap array (H, W) with values 0-1
        """
        # Convert to tensor if needed
        if isinstance(img_array, np.ndarray):
            img_tensor = tf.constant(img_array, dtype=tf.float32)
        else:
            img_tensor = img_array
        
        # Find last convolutional layer if not specified
        if last_conv_layer_name is None:
            last_conv_layer_name = self._find_last_conv_layer(model)
        
        if last_conv_layer_name is None:
            raise ValueError("Could not find a convolutional layer in the model")
        
        logger.debug(f"Using convolutional layer: {last_conv_layer_name}")
        
        # Create a model that maps the input image to the activations of the last conv layer
        # as well as the output predictions
        grad_model = tf.keras.models.Model(
            inputs=[model.inputs],
            outputs=[model.get_layer(last_conv_layer_name).output, model.output]
        )
        
        # Compute the gradient of the top predicted class for our input image
        # with respect to the activations of the last conv layer
        with tf.GradientTape() as tape:
            last_conv_layer_output, preds = grad_model(img_tensor)
            
            if pred_index is None:
                pred_index = tf.argmax(preds[0])
            
            class_channel = preds[:, pred_index]
        
        # Gradient of the output neuron (top predicted or chosen class)
        # with regard to the output feature map of the last conv layer
        grads = tape.gradient(class_channel, last_conv_layer_output)
        
        # Vector of mean intensity of the gradient over a specific feature map channel
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        # Multiply each channel in the feature map array by its importance
        last_conv_layer_output = last_conv_layer_output[0]
        heatmap = last_conv_layer_output @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        
        # Normalize the heatmap between 0 and 1
        heatmap = tf.maximum(heatmap, 0) / tf.math.reduce_max(heatmap)
        
        return heatmap.numpy()
    
    def generate_ensemble_gradcam(
        self,
        image_path: str,
        densenet_model: tf.keras.Model,
        resnet_model: tf.keras.Model,
        preprocessed_image: np.ndarray,
        predicted_class: str,
        class_labels: List[str]
    ) -> Tuple[str, np.ndarray]:
        """
        Generate Grad-CAM heatmap for ensemble model by combining both models
        
        Args:
            image_path: Path to original image
            densenet_model: DenseNet121 model
            resnet_model: ResNet50 model
            preprocessed_image: Preprocessed image array (1, 224, 224, 3)
            predicted_class: Predicted class name
            class_labels: List of class labels
            
        Returns:
            Tuple of (output_path, heatmap_array)
        """
        try:
            pred_index = class_labels.index(predicted_class)
        except ValueError:
            logger.warning(f"Class '{predicted_class}' not found in labels, using index 0")
            pred_index = 0
        
        logger.info(f"🔍 Generating Grad-CAM for class: {predicted_class} (index: {pred_index})")
        
        # Generate Grad-CAM from both models
        try:
            densenet_heatmap = self.make_gradcam_heatmap(
                preprocessed_image,
                densenet_model,
                pred_index=pred_index
            )
            logger.debug("✅ DenseNet121 Grad-CAM generated")
        except Exception as e:
            logger.warning(f"⚠️ Failed to generate DenseNet121 Grad-CAM: {e}")
            densenet_heatmap = None
        
        try:
            resnet_heatmap = self.make_gradcam_heatmap(
                preprocessed_image,
                resnet_model,
                pred_index=pred_index
            )
            logger.debug("✅ ResNet50 Grad-CAM generated")
        except Exception as e:
            logger.warning(f"⚠️ Failed to generate ResNet50 Grad-CAM: {e}")
            resnet_heatmap = None
        
        # Combine heatmaps (average them)
        if densenet_heatmap is not None and resnet_heatmap is not None:
            combined_heatmap = (densenet_heatmap + resnet_heatmap) / 2.0
            logger.debug("✅ Combined ensemble Grad-CAM created")
        elif densenet_heatmap is not None:
            combined_heatmap = densenet_heatmap
            logger.debug("✅ Using DenseNet121 Grad-CAM only")
        elif resnet_heatmap is not None:
            combined_heatmap = resnet_heatmap
            logger.debug("✅ Using ResNet50 Grad-CAM only")
        else:
            raise RuntimeError("Failed to generate Grad-CAM from both models")
        
        # Load original image for overlay
        original_img = Image.open(image_path)
        original_img = original_img.convert('RGB')
        original_img = original_img.resize((224, 224), Image.BILINEAR)
        original_array = np.array(original_img)
        
        # Resize heatmap to match image
        if combined_heatmap.shape != (224, 224):
            if CV2_AVAILABLE:
                combined_heatmap = cv2.resize(combined_heatmap, (224, 224))
            else:
                # Fallback: use PIL to resize
                heatmap_pil = Image.fromarray((combined_heatmap * 255).astype(np.uint8))
                heatmap_pil = heatmap_pil.resize((224, 224), Image.BILINEAR)
                combined_heatmap = np.array(heatmap_pil).astype(np.float32) / 255.0
        
        # Create heatmap visualization
        heatmap_uint8 = (combined_heatmap * 255).astype(np.uint8)
        
        # Apply colormap (jet colormap: blue=low, red=high activation)
        if CV2_AVAILABLE:
            heatmap_colored = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
            heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        else:
            # Fallback: use matplotlib colormap
            try:
                import matplotlib.cm as cm
                heatmap_colored = (cm.jet(combined_heatmap)[:, :, :3] * 255).astype(np.uint8)
            except ImportError:
                # Last resort: create a simple heatmap (red=high, blue=low)
                # Convert grayscale to RGB heatmap manually
                heatmap_normalized = combined_heatmap  # Already 0-1
                # Create RGB: Red channel increases, Blue channel decreases
                heatmap_colored = np.zeros((224, 224, 3), dtype=np.uint8)
                heatmap_colored[:, :, 0] = (heatmap_normalized * 255).astype(np.uint8)  # Red
                heatmap_colored[:, :, 1] = (heatmap_normalized * 128).astype(np.uint8)  # Green
                heatmap_colored[:, :, 2] = ((1 - heatmap_normalized) * 255).astype(np.uint8)  # Blue
        
        # Superimpose heatmap on original image
        superimposed_img = (heatmap_colored * 0.4 + original_array * 0.6).astype(np.uint8)
        
        # Save the visualization
        output_filename = f"gradcam_{uuid.uuid4().hex[:8]}.png"
        output_path = self.output_dir / output_filename
        
        output_image = Image.fromarray(superimposed_img)
        output_image.save(output_path)
        
        logger.info(f"✅ Grad-CAM visualization saved: {output_path}")
        
        return str(output_path), combined_heatmap
    
    def _find_last_conv_layer(self, model: tf.keras.Model) -> Optional[str]:
        """
        Find the last convolutional layer in a model
        
        Args:
            model: Keras model
            
        Returns:
            Name of last convolutional layer, or None if not found
        """
        # Common layer name patterns for convolutional layers
        conv_patterns = ['conv', 'convolution', 'conv2d']
        
        last_conv = None
        for layer in reversed(model.layers):
            layer_name_lower = layer.name.lower()
            if any(pattern in layer_name_lower for pattern in conv_patterns):
                # Check if it's actually a convolutional layer
                if isinstance(layer, (tf.keras.layers.Conv2D, tf.keras.layers.SeparableConv2D)):
                    last_conv = layer.name
                    break
        
        if last_conv:
            logger.debug(f"Found last conv layer: {last_conv}")
        else:
            # Try to find any layer with 'conv' in name (for pre-trained models)
            for layer in reversed(model.layers):
                if 'conv' in layer.name.lower():
                    last_conv = layer.name
                    logger.debug(f"Found conv-like layer: {last_conv}")
                    break
        
        return last_conv


# Global service instance
_gradcam_service: Optional[GradCAMService] = None


def get_gradcam_service() -> GradCAMService:
    """
    Get or create the global Grad-CAM service instance
    
    Returns:
        GradCAMService instance
    """
    global _gradcam_service
    if _gradcam_service is None:
        _gradcam_service = GradCAMService()
    return _gradcam_service

