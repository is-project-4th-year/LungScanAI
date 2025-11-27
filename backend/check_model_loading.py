#!/usr/bin/env python3
"""
Diagnostic script to check if DenseNet121 model can be loaded.
Provides detailed error information and fix suggestions.
"""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(backend_dir))

print("=" * 70)
print("  DenseNet121 Model Loading Diagnostic Tool")
print("=" * 70)
print()

# Check if model file exists
model_path = project_root / "model" / "DenseNet121_HNM_STABILIZED.keras"
print(f"📁 Checking model file: {model_path}")
print()

if not model_path.exists():
    print("❌ ERROR: Model file not found!")
    print(f"   Expected location: {model_path}")
    print()
    print("💡 SOLUTION: Place DenseNet121_HNM_STABILIZED.keras in the model/ folder")
    sys.exit(1)

print(f"✅ Model file found: {model_path.stat().st_size / (1024*1024):.2f} MB")
print()

# Try importing TensorFlow
print("📦 Checking TensorFlow installation...")
try:
    import tensorflow as tf
    print(f"✅ TensorFlow version: {tf.__version__}")
    print()
except ImportError as e:
    print(f"❌ ERROR: TensorFlow not installed: {e}")
    print("   Run: pip install tensorflow")
    sys.exit(1)

# Try applying compatibility patches
print("🔧 Applying compatibility patches...")
try:
    from app.services.model_service import _patch_keras_compatibility
    _patch_keras_compatibility()
    print("✅ Compatibility patches applied")
    print()
except Exception as e:
    print(f"⚠️  Warning: Could not apply some patches: {e}")
    print()

# Define custom loss function
print("📝 Defining custom loss function...")
import tensorflow as tf

def cost_sensitive_binary_crossentropy(y_true, y_pred):
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")
print()

# Try loading the model
print("🔄 Attempting to load model...")
print("   This may take a moment...")
print()

try:
    from tensorflow.keras.models import load_model
    
    model = load_model(
        str(model_path),
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False,
        safe_mode=False
    )
    
    print("=" * 70)
    print("  ✅ SUCCESS: Model loaded successfully!")
    print("=" * 70)
    print()
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    print(f"   Number of layers: {len(model.layers)}")
    print()
    print("✅ Your model is ready to use!")
    print()
    sys.exit(0)
    
except Exception as e:
    error_str = str(e)
    
    print("=" * 70)
    print("  ❌ FAILED: Model could not be loaded")
    print("=" * 70)
    print()
    
    if "'str' object has no attribute 'as_list'" in error_str:
        print("🔍 DIAGNOSIS: Serialization Incompatibility")
        print()
        print("   The model file has tensor shapes stored as strings instead of")
        print("   proper tensor objects. This is a deep serialization issue that")
        print("   cannot be fixed with runtime patches.")
        print()
        print("💡 SOLUTION:")
        print()
        print("   The model MUST be re-saved from the original training environment.")
        print("   Runtime patches cannot fix this issue.")
        print()
        print("   Steps:")
        print("   1. Open your original training notebook/environment")
        print("   2. Load the model (it should load fine there):")
        print("      >>> model = tf.keras.models.load_model('DenseNet121_HNM_STABILIZED.keras', compile=False)")
        print("   3. Re-save it:")
        print("      >>> model.save('DenseNet121_HNM_STABILIZED_FIXED.keras')")
        print("   4. Replace the model file in your project")
        print()
        print("   NOTE: Re-saving in Google Colab may not work if the model")
        print("   was originally saved in a different environment. You need")
        print("   the EXACT same TensorFlow/Keras version used during training.")
        print()
    elif "incompatible" in error_str.lower() or "version" in error_str.lower():
        print("🔍 DIAGNOSIS: Version Mismatch")
        print()
        print("   The model was saved with a different TensorFlow/Keras version.")
        print()
        print("💡 SOLUTION:")
        print("   Re-save the model using TensorFlow 2.13+ in Google Colab.")
        print("   See: COLAB_CELL_2_LOAD_MODEL.py")
        print()
    else:
        print("🔍 DIAGNOSIS: Unknown Error")
        print()
        print(f"   Error: {error_str[:200]}")
        print()
        print("💡 SOLUTION:")
        print("   Check the error message above for specific details.")
        print()
    
    print("=" * 70)
    print("  Error Details (for debugging):")
    print("=" * 70)
    print(error_str)
    print()
    
    sys.exit(1)

