"""
CT Scan Validator Service
Validates that uploaded images are legitimate CT scans before analysis
"""

import numpy as np
from PIL import Image
from pathlib import Path
import logging
from typing import Tuple, Dict
import os

# Try to import OpenCV (optional - has fallback)
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

logger = logging.getLogger(__name__)


class CTScanValidator:
    """
    Service to validate if an uploaded image is a legitimate CT scan
    """
    
    def __init__(self):
        """Initialize the CT scan validator"""
        # Thresholds for CT scan validation
        # Balanced to accept legitimate CT scans while rejecting photos
        # Priority: Reject photos (skin tones, color) rather than reject CT scans
        
        # Grayscale checks (CT scans are mostly grayscale, but may have slight variations)
        self.MIN_GRAYSCALE_RATIO = 0.82  # CT scans should be mostly grayscale (82%+)
        self.MAX_COLOR_VARIANCE = 0.10  # Color variance should be low (10%)
        
        # Photo-specific detection (these catch photos reliably)
        self.MAX_SKIN_TONE_RATIO = 0.08  # Portraits have skin tones (8% - strict)
        self.MAX_SATURATION = 0.25  # Photos have higher saturation (25%)
        self.MAX_EDGE_DENSITY = 0.18  # Photos have high edge density (18%)
        
        # Quality checks (ensure CT scan has good characteristics)
        self.MIN_CONTRAST = 12  # Minimum contrast for CT scans
        self.MIN_ENTROPY = 3.5  # Minimum entropy - CT scans have detail
        
        # Additional checks
        self.MAX_ASPECT_RATIO = 3.0  # CT scans are usually square-ish
        self.MIN_UNIFORMITY = 0.60  # CT scans have relatively uniform distribution
    
    def validate_ct_scan(self, image_path: str) -> Tuple[bool, str, Dict]:
        """
        Validate if an image is a legitimate CT scan
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple of (is_valid, error_message, validation_details)
            is_valid: True if image appears to be a CT scan
            error_message: Description of why validation failed (if any)
            validation_details: Dictionary with validation metrics
        """
        try:
            path = Path(image_path)
            file_ext = path.suffix.lower()
            
            # Check DICOM files first
            if file_ext in ['.dcm', '.dicom']:
                return self._validate_dicom_file(image_path)
            
            # Validate regular image files
            return self._validate_image_file(image_path)
            
        except Exception as e:
            logger.error(f"Error validating CT scan {image_path}: {str(e)}", exc_info=True)
            return False, f"Validation error: {str(e)}", {}
    
    def _validate_dicom_file(self, image_path: str) -> Tuple[bool, str, Dict]:
        """
        Validate DICOM file
        
        Args:
            image_path: Path to DICOM file
            
        Returns:
            Tuple of (is_valid, error_message, validation_details)
        """
        try:
            import pydicom
            
            ds = pydicom.dcmread(image_path)
            
            # Check Modality tag (CT scans should have Modality='CT')
            modality = getattr(ds, 'Modality', None)
            if modality:
                if modality.upper() == 'CT':
                    return True, "", {"modality": modality, "dicom_valid": True}
                else:
                    return False, f"Invalid DICOM modality: '{modality}'. Expected 'CT' for CT scans.", {
                        "modality": modality,
                        "dicom_valid": False
                    }
            
            # If no modality tag, check if it has pixel data (might still be valid)
            if hasattr(ds, 'pixel_array'):
                return True, "", {"modality": "Unknown", "dicom_valid": True, "has_pixel_data": True}
            
            return False, "Invalid DICOM file: Missing required DICOM metadata.", {
                "dicom_valid": False,
                "has_modality": False
            }
            
        except ImportError:
            # pydicom not installed - fall back to image validation
            logger.warning("pydicom not installed, validating DICOM as regular image")
            return self._validate_image_file(image_path)
        except Exception as e:
            logger.error(f"Error validating DICOM file: {str(e)}")
            return False, f"Invalid DICOM file: {str(e)}", {}
    
    def _validate_image_file(self, image_path: str) -> Tuple[bool, str, Dict]:
        """
        Validate regular image file (PNG, JPG, etc.) by analyzing image characteristics
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (is_valid, error_message, validation_details)
        """
        try:
            # Load image
            img = Image.open(image_path)
            img_array = np.array(img)
            
            # Convert to RGB if needed
            if len(img_array.shape) == 2:
                # Already grayscale
                gray_array = img_array
                rgb_array = np.stack([gray_array, gray_array, gray_array], axis=-1)
            elif img_array.shape[2] == 4:
                # RGBA - remove alpha channel
                rgb_array = img_array[:, :, :3]
                if CV2_AVAILABLE:
                    gray_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2GRAY)
                else:
                    gray_array = np.mean(rgb_array, axis=2).astype(np.uint8)
            else:
                rgb_array = img_array
                if CV2_AVAILABLE:
                    gray_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2GRAY)
                else:
                    # Fallback: convert RGB to grayscale using standard formula
                    gray_array = np.mean(rgb_array, axis=2).astype(np.uint8)
            
            # Calculate validation metrics
            metrics = {}
            
            # 1. Grayscale ratio check (CT scans are typically grayscale)
            # Measure how similar R, G, B channels are
            if len(rgb_array.shape) == 3:
                r_channel = rgb_array[:, :, 0].astype(np.float32)
                g_channel = rgb_array[:, :, 1].astype(np.float32)
                b_channel = rgb_array[:, :, 2].astype(np.float32)
                
                # Calculate channel differences
                rg_diff = np.mean(np.abs(r_channel - g_channel))
                gb_diff = np.mean(np.abs(g_channel - b_channel))
                rb_diff = np.mean(np.abs(r_channel - b_channel))
                
                avg_diff = (rg_diff + gb_diff + rb_diff) / 3.0
                max_possible_diff = 255.0
                grayscale_ratio = 1.0 - (avg_diff / max_possible_diff)
                metrics['grayscale_ratio'] = float(grayscale_ratio)
            else:
                grayscale_ratio = 1.0
                metrics['grayscale_ratio'] = 1.0
            
            # 2. Contrast check (CT scans have good contrast)
            contrast = float(np.std(gray_array))
            metrics['contrast'] = contrast
            
            # 3. Color variance (should be low for grayscale CT scans)
            if len(rgb_array.shape) == 3:
                # Calculate variance in color channels
                channel_variance = np.var([np.std(rgb_array[:, :, 0]), 
                                          np.std(rgb_array[:, :, 1]), 
                                          np.std(rgb_array[:, :, 2])])
                normalized_variance = float(channel_variance / (255.0 ** 2))
                metrics['color_variance'] = normalized_variance
            else:
                metrics['color_variance'] = 0.0
                normalized_variance = 0.0
            
            # 4. Entropy check (CT scans have sufficient information content)
            # Calculate histogram
            hist, _ = np.histogram(gray_array.flatten(), bins=256, range=(0, 256))
            hist = hist[hist > 0]  # Remove zero bins
            if len(hist) > 0:
                hist_normalized = hist / hist.sum()
                entropy = -np.sum(hist_normalized * np.log2(hist_normalized + 1e-10))
                metrics['entropy'] = float(entropy)
            else:
                entropy = 0.0
                metrics['entropy'] = 0.0
            
            # 5. Check for photo characteristics (faces, portraits, etc.)
            # Photos of people have distinct patterns - check for these
            
            # Edge detection for portrait/photo detection
            edge_density = 0.0
            if CV2_AVAILABLE:
                try:
                    # Detect edges (portraits have many edges from faces, clothing, backgrounds)
                    edges = cv2.Canny(gray_array, 50, 150)
                    edge_density = float(np.sum(edges > 0) / (edges.shape[0] * edges.shape[1]))
                    metrics['edge_density'] = edge_density
                except Exception:
                    pass
            
            # Check for skin tone patterns (typical of portraits)
            skin_tone_ratio = 0.0
            if len(rgb_array.shape) == 3:
                try:
                    # Common skin tone ranges in RGB (approximate)
                    # This is a simple heuristic - portraits often have skin tones
                    r = rgb_array[:, :, 0].astype(np.float32)
                    g = rgb_array[:, :, 1].astype(np.float32)
                    b = rgb_array[:, :, 2].astype(np.float32)
                    
                    # Basic skin tone detection (R > G > B roughly)
                    skin_mask = (r > 95) & (g > 40) & (b > 20) & \
                                (r > g) & (g > b) & \
                                ((r - g) > 15) & \
                                (r > b)
                    skin_tone_ratio = float(np.sum(skin_mask) / (rgb_array.shape[0] * rgb_array.shape[1]))
                    metrics['skin_tone_ratio'] = skin_tone_ratio
                except Exception:
                    pass
            
            # Check for high color saturation (photos are more saturated than CT scans)
            saturation = 0.0
            if len(rgb_array.shape) == 3:
                try:
                    # Calculate saturation using HSV-like method
                    max_channel = np.max(rgb_array, axis=2).astype(np.float32)
                    min_channel = np.min(rgb_array, axis=2).astype(np.float32)
                    delta = max_channel - min_channel
                    saturation = float(np.mean(delta / (max_channel + 1e-6)))
                    metrics['saturation'] = saturation
                except Exception:
                    pass
            
            # Additional checks for photo detection
            # Aspect ratio check (photos often have different aspect ratios than CT scans)
            aspect_ratio = max(rgb_array.shape[0], rgb_array.shape[1]) / min(rgb_array.shape[0], rgb_array.shape[1])
            metrics['aspect_ratio'] = aspect_ratio
            
            # Pixel distribution uniformity (CT scans have more uniform distribution)
            # Calculate coefficient of variation (std/mean) for pixel intensities
            pixel_uniformity = 1.0 - (np.std(gray_array) / (np.mean(gray_array) + 1e-6))
            pixel_uniformity = max(0, min(1, pixel_uniformity))  # Clamp to [0, 1]
            metrics['pixel_uniformity'] = pixel_uniformity
            
            # Face-like pattern detection - REMOVED
            # CT scans can have circular structures (ribcage, lung cavities) that look like circles
            # This was causing false positives. We rely on skin tone detection instead.
            face_like_pattern = False
            metrics['face_like_patterns'] = 0
            
            # Validation decision - Focus on detecting photos, allow CT scans
            validation_errors = []
            
            # PRIORITY 1: Photo-specific detection (most reliable way to catch photos)
            # Only reject if MULTIPLE photo indicators are present to avoid false positives on CT scans
            
            # 1. Skin tone detection (MOST RELIABLE - only reject if combined with other photo indicators)
            # CT scans should have NO skin tones, but we need to be careful not to reject based on this alone
            if skin_tone_ratio > self.MAX_SKIN_TONE_RATIO:
                # Only reject if skin tones are significant AND there are other photo indicators
                if skin_tone_ratio > 0.12 or (saturation > 0.15 and normalized_variance > 0.06):
                    validation_errors.append(
                        f"⚠️ PORTRAIT DETECTED: Image contains skin tones ({skin_tone_ratio:.1%}%, max: {self.MAX_SKIN_TONE_RATIO:.0%}%). "
                        f"CT scans do not contain portraits or photographs of people."
                    )
            
            # Face pattern detection removed - CT scans can have circular anatomical structures
            # that could be mistaken for faces. We rely on skin tone detection instead.
            
            # 2. High saturation WITH high color variance (indicates color photos)
            # Only reject if BOTH are high (CT scans can have slight saturation from compression)
            if saturation > self.MAX_SATURATION and normalized_variance > 0.08:
                validation_errors.append(
                    f"⚠️ COLOR PHOTO: High color saturation detected ({saturation:.2f}, max: {self.MAX_SATURATION}). "
                    f"CT scans have low saturation."
                )
            
            # 3. High edge density WITH high color variance (typical of photos)
            # CT scans can have edges, but not combined with high color variance
            if edge_density > self.MAX_EDGE_DENSITY and normalized_variance > 0.08:
                validation_errors.append(
                    f"⚠️ PHOTOGRAPH: High edge density typical of portraits ({edge_density:.2f}, max: {self.MAX_EDGE_DENSITY}). "
                    f"CT scans have more uniform edge patterns."
                )
            
            # PRIORITY 2: Basic grayscale checks (CT scans should be mostly grayscale)
            # Be lenient here - CT scans can have slight color variations from compression/processing
            
            # 4. Very low grayscale ratio (strongly indicates color photo)
            # Only reject if it's VERY low AND has other photo indicators
            if grayscale_ratio < 0.75:  # Very low threshold - only reject obvious color photos
                if normalized_variance > 0.10 or saturation > 0.25:
                    validation_errors.append(
                        f"⚠️ COLOR PHOTO: Image appears to be a color photograph "
                        f"(grayscale: {grayscale_ratio:.1%}). "
                        f"CT scans are grayscale medical images."
                    )
            
            # 5. Very high color variance (indicates color photo)
            # Only reject if it's VERY high AND has other photo characteristics
            if normalized_variance > 0.15:  # Very high threshold
                if saturation > 0.20 or skin_tone_ratio > 0.05:
                    validation_errors.append(
                        f"⚠️ COLOR PHOTO: Image contains significant color information "
                        f"(variance: {normalized_variance:.3f}). "
                        f"CT scans are grayscale."
                    )
            
            # PRIORITY 3: Quality checks (ensure it's a valid medical image)
            
            # 7. Very low contrast (might be corrupted or invalid)
            if contrast < self.MIN_CONTRAST:
                validation_errors.append(
                    f"Low contrast ({contrast:.2f}, required: {self.MIN_CONTRAST}). "
                    f"CT scans typically have good contrast. Please check if the image is valid."
                )
            
            # 8. Very low entropy (might be blank or corrupted)
            if entropy < self.MIN_ENTROPY:
                validation_errors.append(
                    f"Low information content (entropy: {entropy:.2f}, required: {self.MIN_ENTROPY}). "
                    f"CT scans contain rich medical imaging data. Please check if the image is valid."
                )
            
            # FAIL-SAFE: Combined photo indicators
            # If multiple photo-like characteristics are present, reject even if individually they pass
            photo_indicators = 0
            if skin_tone_ratio > 0.05:
                photo_indicators += 1
            if saturation > 0.20 and normalized_variance > 0.06:
                photo_indicators += 1
            if edge_density > 0.18 and normalized_variance > 0.06:
                photo_indicators += 1
            if normalized_variance > 0.10 and grayscale_ratio < 0.85:
                photo_indicators += 1
            
            # If 3+ photo indicators present, it's likely a photo
            # Skin tones + high color variance + low grayscale = photo
            if photo_indicators >= 3:
                validation_errors.append(
                    f"⚠️ PHOTOGRAPH: Multiple characteristics indicate this is a photograph, not a CT scan. "
                    f"Please upload a legitimate medical CT scan image (DICOM or grayscale CT scan)."
                )
            
            # Special case: High skin tones + high saturation = portrait photo
            if skin_tone_ratio > 0.05 and saturation > 0.15:
                validation_errors.append(
                    f"⚠️ PORTRAIT PHOTO: Image shows characteristics of a portrait photograph "
                    f"(skin tones + color saturation). CT scans are grayscale medical images."
                )
            
            # Final validation - REJECT if ANY errors found
            is_valid = len(validation_errors) == 0
            
            if is_valid:
                # Log successful validation with metrics for debugging
                logger.info(
                    f"✅ CT scan validation passed: "
                    f"grayscale={grayscale_ratio:.2%}, variance={normalized_variance:.3f}, "
                    f"edges={edge_density:.2f}, saturation={saturation:.2f}"
                )
                return True, "", metrics
            else:
                # Create user-friendly error message
                primary_error = validation_errors[0] if validation_errors else "Image validation failed"
                
                error_message = (
                    "🚫 REJECTED: This is not a CT scan image.\n\n"
                    "The system has detected that you uploaded a regular photograph or non-medical image. "
                    "Only legitimate CT scan images are accepted for analysis.\n\n"
                    f"⚠️ Issue: {primary_error}\n\n"
                    "Please upload one of the following:\n"
                    "• A DICOM file (.dcm, .dicom) from a CT scanner\n"
                    "• A grayscale image of a CT scan slice showing lung anatomy\n\n"
                    "The system cannot analyze portraits, photographs, or other non-medical images."
                )
                
                # Log rejection with full details for debugging
                logger.warning(
                    f"🚫 Image REJECTED: {validation_errors[0] if validation_errors else 'Unknown reason'}. "
                    f"Metrics: grayscale={grayscale_ratio:.2%}, variance={normalized_variance:.3f}, "
                    f"edges={edge_density:.2f}, saturation={saturation:.2f}, "
                    f"skin_tones={skin_tone_ratio:.2%}"
                )
                
                return False, error_message, metrics
                
        except Exception as e:
            logger.error(f"Error validating image file: {str(e)}", exc_info=True)
            return False, f"Error analyzing image: {str(e)}", {}


# Global validator instance
_validator: CTScanValidator = None


def get_ct_scan_validator() -> CTScanValidator:
    """Get or create the global CT scan validator instance"""
    global _validator
    if _validator is None:
        _validator = CTScanValidator()
    return _validator

