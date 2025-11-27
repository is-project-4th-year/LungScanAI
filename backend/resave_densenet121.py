"""
Script to re-save DenseNet121 model with compatibility fixes
This resolves tensor serialization issues ('str' object has no attribute 'as_list')
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(Path(__file__).parent))

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
import logging

# Suppress all logging
logging.getLogger('tensorflow').setLevel(logging.ERROR)
logging.getLogger('keras').setLevel(logging.ERROR)

def resave_densenet121():
    """Re-save DenseNet121 model with compatibility fixes"""
    
    # Apply compatibility patches first
    print("🔄 Applying compatibility patches...")
    try:
        from app.services.model_service import _patch_keras_compatibility
        _patch_keras_compatibility()
        print("✅ Compatibility patches applied")
    except Exception as e:
        print(f"⚠️ Warning: Could not apply some patches: {e}")
    
    # Define paths
    model_dir = project_root / "model"
    input_model = model_dir / "DenseNet121_HNM_STABILIZED.keras"
    output_model = model_dir / "DenseNet121_HNM_STABILIZED_FIXED.keras"
    
    if not input_model.exists():
        print(f"❌ Error: Model not found at {input_model}")
        return False
    
    print(f"\n📦 Loading model: {input_model.name}")
    print(f"   Size: {input_model.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        # Define custom loss function
        def cost_sensitive_binary_crossentropy(y_true, y_pred):
            y_true = tf.cast(y_true, tf.float32)
            bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
            FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
            FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
            loss_weights = tf.ones_like(y_true) + FP_weight
            return bce * loss_weights
        
        # Try loading with safe_mode=False and custom objects
        print("   🔄 Attempting to load model...")
        try:
            model = tf.keras.models.load_model(
                str(input_model),
                custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
                compile=False,
                safe_mode=False  # Disable safe mode to allow loading
            )
        except Exception as e:
            print(f"   ⚠️ Failed with safe_mode=False: {e}")
            print("   🔄 Trying with safe_mode=True...")
            model = tf.keras.models.load_model(
                str(input_model),
                custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
                compile=False,
                safe_mode=True
            )
        
        print(f"   ✅ Model loaded successfully!")
        print(f"      Input shape: {model.input_shape}")
        print(f"      Output shape: {model.output_shape}")
        print(f"      Parameters: {model.count_params():,}")
        
        # Re-save the model
        print(f"\n💾 Re-saving model: {output_model.name}")
        model.save(str(output_model))
        
        print(f"   ✅ Model saved successfully!")
        print(f"      New size: {output_model.stat().st_size / 1024 / 1024:.2f} MB")
        
        # Test loading the new model
        print(f"\n🧪 Testing new model...")
        test_model = tf.keras.models.load_model(
            str(output_model),
            custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
            compile=False
        )
        print(f"   ✅ New model loads successfully!")
        
        print(f"\n✅✅✅ Re-save complete! ✅✅✅")
        print(f"\n📝 Next steps:")
        print(f"   1. Update backend/app/core/config.py:")
        print(f"      DEFAULT_MODEL = 'DenseNet121'")
        print(f"   2. Rename or replace the old model:")
        print(f"      mv {input_model} {input_model}.backup")
        print(f"      mv {output_model} {input_model}")
        print(f"   3. Restart your backend server")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("  DenseNet121 Model Re-save Script")
    print("="*60)
    print()
    
    success = resave_densenet121()
    
    print()
    print("="*60)
    sys.exit(0 if success else 1)

