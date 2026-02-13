#!/usr/bin/env python3
"""
Re-save models in TensorFlow 2.13 compatible format using compatibility patches.
This script loads models with our patches and immediately re-saves them.
"""

import os
import sys
import shutil
from pathlib import Path
import tensorflow as tf
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

print("🔧 Model Re-saving Script")
print(f"TensorFlow version: {tf.__version__}\n")

# Import our compatibility patches FIRST
print("📦 Loading compatibility patches...")
from app.services.model_service import _patch_keras_compatibility
_patch_keras_compatibility()
print("✅ Patches loaded\n")

# Get model directory
script_dir = Path(__file__).parent
project_root = script_dir.parent
model_dir = project_root / "model"

if not model_dir.exists():
    print(f"❌ Model directory not found: {model_dir}")
    sys.exit(1)

# Target models to re-save
target_models = [
    "ResNet50_advanced_best_tf215.keras",
    "EfficientNetB0_advanced_best_tf215.keras"
]

print(f"📂 Model directory: {model_dir}\n")

success_count = 0
failed_count = 0

for model_name in target_models:
    model_file = model_dir / model_name
    
    if not model_file.exists():
        print(f"⏭️  Skipping {model_name} (file not found)")
        continue
    
    print(f"{'='*60}")
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        # Create backup first
        backup_file = model_file.with_suffix('.keras.backup')
        if not backup_file.exists():
            print(f"   💾 Creating backup: {backup_file.name}")
            shutil.copy2(model_file, backup_file)
        else:
            print(f"   ✓ Backup already exists: {backup_file.name}")
        
        # Try to load model with all compatibility patches
        print(f"   📥 Loading model with compatibility patches...")
        
        # Apply additional workarounds for loading
        import sys
        import types
        
        # Create compatibility shim (already done by patches, but ensure it's there)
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
        
        # Try loading with custom_objects for known layer types
        custom_objects = {}
        
        try:
            # Import all common layers as custom objects
            from keras.src.layers import (
                ZeroPadding2D, Conv2D, Rescaling, LayerNormalization,
                BatchNormalization, Dense, GlobalAveragePooling2D,
                MaxPooling2D, Activation, Dropout, Add, Multiply
            )
            
            custom_objects = {
                'ZeroPadding2D': ZeroPadding2D,
                'Conv2D': Conv2D,
                'Rescaling': Rescaling,
                'LayerNormalization': LayerNormalization,
                'BatchNormalization': BatchNormalization,
                'Dense': Dense,
                'GlobalAveragePooling2D': GlobalAveragePooling2D,
                'MaxPooling2D': MaxPooling2D,
                'Activation': Activation,
                'Dropout': Dropout,
                'Add': Add,
                'Multiply': Multiply,
                'Functional': tf.keras.Model,
            }
        except Exception as e:
            print(f"   ⚠️  Warning: Could not import all layers: {e}")
        
        # Try loading model
        model = None
        try:
            model = tf.keras.models.load_model(
                str(model_file),
                compile=False,
                safe_mode=False,
                custom_objects=custom_objects
            )
            print(f"   ✅ Model loaded successfully!")
            print(f"      Input shape: {model.input_shape}")
            print(f"      Output shape: {model.output_shape}")
        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ Failed to load: {error_msg[:150]}")
            
            # Try alternative loading strategies
            print(f"   🔄 Trying alternative loading strategies...")
            
            # Strategy 2: Try with safe_mode=True
            try:
                model = tf.keras.models.load_model(
                    str(model_file),
                    compile=False,
                    safe_mode=True,
                    custom_objects=custom_objects
                )
                print(f"   ✅ Model loaded with safe_mode=True!")
            except Exception as e2:
                print(f"   ❌ Alternative strategy also failed")
                failed_count += 1
                continue
        
        if model is None:
            failed_count += 1
            continue
        
        # Re-save the model
        output_file = model_dir / f"{model_file.stem}_fixed.keras"
        print(f"   💾 Re-saving as: {output_file.name}")
        
        try:
            model.save(str(output_file), save_format='keras')
            print(f"   ✅ Successfully re-saved: {output_file.name}")
            print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB\n")
            
            # Verify the new model can be loaded
            print(f"   🔍 Verifying saved model...")
            test_model = tf.keras.models.load_model(
                str(output_file),
                compile=False,
                safe_mode=False
            )
            print(f"   ✅ Verification successful - new model loads correctly!\n")
            
            success_count += 1
            
        except Exception as e:
            print(f"   ❌ Failed to save model: {str(e)[:150]}")
            failed_count += 1
            if output_file.exists():
                output_file.unlink()  # Remove failed save
        
    except Exception as e:
        print(f"   ❌ Error processing {model_name}: {str(e)[:200]}")
        failed_count += 1
        continue

print(f"{'='*60}")
print(f"📊 Summary")
print(f"{'='*60}")
print(f"✅ Successfully re-saved: {success_count}/{len(target_models)}")
print(f"❌ Failed: {failed_count}/{len(target_models)}")

if success_count > 0:
    print(f"\n✅ Success! Update your config file:")
    print(f"   backend/app/core/config.py")
    print(f"   Change DEFAULT_MODEL to:")
    for model_name in target_models:
        fixed_name = f"{Path(model_name).stem}_fixed"
        print(f"      DEFAULT_MODEL = \"{fixed_name}\"")
    
    print(f"\n💡 Restart your server to load the new models!")

if failed_count > 0:
    print(f"\n⚠️  Some models failed to re-save.")
    print(f"💡 These models may need to be re-saved from original training code.")
    print(f"   Or try using TensorFlow 2.13 with this script.")

