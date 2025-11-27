"""
LOCAL RE-SAVE SCRIPT: Re-save DenseNet121 model on your local machine
This uses your existing TensorFlow 2.15.0 - no Colab needed!
Run this in your backend virtual environment
"""

import tensorflow as tf
import numpy as np
from pathlib import Path
import os
import sys
import types

print("="*60)
print("  LOCAL MODEL RE-SAVE")
print("="*60)
print(f"TensorFlow version: {tf.__version__}")
print()

# ============================================================================
# Apply Compatibility Patches from model_service.py
# ============================================================================
print("🔧 Applying compatibility patches from model_service.py...")

# Add backend to path to import model_service
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

try:
    from app.services.model_service import _patch_keras_compatibility
    _patch_keras_compatibility()
    print("✅ Full compatibility patches applied successfully")
except Exception as e:
    print(f"⚠️ Could not import full patches: {e}")
    print("   Trying manual basic patches...")
    
    # Basic manual patches as fallback
    if 'keras.src.models.functional' not in sys.modules:
        if 'keras.src' not in sys.modules:
            keras_src = types.ModuleType('keras.src')
            sys.modules['keras.src'] = keras_src
        else:
            keras_src = sys.modules['keras.src']
        
        if 'keras.src.models' not in sys.modules:
            keras_src.models = types.ModuleType('keras.src.models')
            sys.modules['keras.src.models'] = keras_src.models
        
        if 'keras.src.models.functional' not in sys.modules:
            keras_src.models.functional = types.ModuleType('keras.src.models.functional')
            keras_src.models.functional.Functional = tf.keras.Model
            sys.modules['keras.src.models.functional'] = keras_src.models.functional
    
    print("✅ Basic compatibility patches applied")

print()

# ============================================================================
# Define paths
# ============================================================================
project_root = Path(__file__).parent
model_dir = project_root / "model"
input_model = model_dir / "DenseNet121_HNM_STABILIZED.keras"
output_model = model_dir / "DenseNet121_HNM_STABILIZED_REFRESHED.keras"

print(f"📂 Input:  {input_model.name}")
print(f"📂 Output: {output_model.name}")

if not input_model.exists():
    print(f"\n❌ Model not found: {input_model}")
    print(f"   Looking for: {input_model.absolute()}")
    sys.exit(1)

input_size = input_model.stat().st_size / (1024 * 1024)
print(f"   Size: {input_size:.2f} MB")
print()

# ============================================================================
# Define Custom Loss Function
# ============================================================================
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    """Custom loss function - REQUIRED for loading"""
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")

# ============================================================================
# Load Model
# ============================================================================
print("\n" + "="*60)
print("  LOADING MODEL")
print("="*60)
print(f"📦 Loading: {input_model.name}")

try:
    model = tf.keras.models.load_model(
        str(input_model),
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False
    )
    print(f"✅ Model loaded successfully!")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    print(f"   Total parameters: {model.count_params():,}")
except Exception as e:
    print(f"\n❌ Failed to load model: {type(e).__name__}")
    print(f"   Error: {str(e)[:300]}")
    print("\n💡 The model might already be incompatible.")
    print("   You may need to get a fresh copy from your training environment.")
    sys.exit(1)

# ============================================================================
# Re-save Model
# ============================================================================
print("\n" + "="*60)
print("  RE-SAVING MODEL")
print("="*60)
print(f"💾 Re-saving with TensorFlow {tf.__version__}...")

try:
    # Create backup
    backup_model = model_dir / f"{input_model.stem}.backup"
    if not backup_model.exists():
        print(f"   Creating backup: {backup_model.name}")
        import shutil
        shutil.copy2(input_model, backup_model)
    
    # Re-save
    model.save(str(output_model))
    
    output_size = output_model.stat().st_size / (1024 * 1024)
    print(f"✅ Model re-saved successfully!")
    print(f"   File: {output_model.name}")
    print(f"   Size: {output_size:.2f} MB")
except Exception as e:
    print(f"❌ Failed to save model: {type(e).__name__}")
    print(f"   Error: {str(e)[:300]}")
    sys.exit(1)

# ============================================================================
# Verify New Model
# ============================================================================
print("\n" + "="*60)
print("  VERIFICATION")
print("="*60)
print("🧪 Testing new model...")

try:
    test_model = tf.keras.models.load_model(
        str(output_model),
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False
    )
    
    print(f"✅ New model loads successfully!")
    print(f"   Input: {test_model.input_shape}")
    print(f"   Output: {test_model.output_shape}")
    
    # Test with dummy input
    dummy = np.random.random((1, 256, 256, 3)).astype(np.float32)
    pred = test_model.predict(dummy, verbose=0)
    print(f"   Test prediction: {pred[0][0]:.4f}")
    print(f"✅ Model is fully functional!")
except Exception as e:
    print(f"❌ Verification failed: {type(e).__name__}")
    print(f"   Error: {str(e)[:300]}")
    sys.exit(1)

# ============================================================================
# Replace Original
# ============================================================================
print("\n" + "="*60)
print("  REPLACING ORIGINAL")
print("="*60)

replace = input("Replace original model? (yes/no): ").strip().lower()
if replace in ['yes', 'y']:
    try:
        # Remove old model
        if input_model.exists():
            old_backup = model_dir / f"{input_model.stem}.old"
            if old_backup.exists():
                old_backup.unlink()
            input_model.rename(old_backup)
        
        # Rename new model
        output_model.rename(input_model)
        
        print(f"✅ Original model replaced!")
        print(f"   Old model backed up as: {old_backup.name}")
        print(f"   New model: {input_model.name}")
    except Exception as e:
        print(f"❌ Failed to replace: {str(e)}")
        print(f"   New model saved as: {output_model.name}")
else:
    print(f"✅ New model saved as: {output_model.name}")
    print(f"   Original model unchanged: {input_model.name}")

print("\n" + "="*60)
print("  ✅ RE-SAVE COMPLETE!")
print("="*60)
print("\n📝 Next steps:")
print("   1. Test the model with your backend")
print("   2. Restart your backend server")
print("   3. The model should now load successfully!")

