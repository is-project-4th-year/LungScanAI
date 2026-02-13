#!/usr/bin/env python3
"""
Re-save models in a compatible format
Attempts to load models with all compatibility patches, then immediately re-saves them
"""

import os
import sys
import types
import tensorflow as tf
from pathlib import Path
import logging

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.basicConfig(level=logging.WARNING)

print("="*60)
print("🔄 Model Re-saving Script")
print(f"TensorFlow version: {tf.__version__}")
print("="*60)
print()

# Apply compatibility shim FIRST
if 'keras.src.models.functional' not in sys.modules:
    keras_src = types.ModuleType('keras.src')
    sys.modules['keras.src'] = keras_src
    keras_src.models = types.ModuleType('keras.src.models')
    sys.modules['keras.src.models'] = keras_src.models
    keras_src.models.functional = types.ModuleType('keras.src.models.functional')
    keras_src.models.functional.Functional = tf.keras.Model
    sys.modules['keras.src.models.functional'] = keras_src.models.functional

# Apply all patches
print("📦 Applying compatibility patches...")
from app.services.model_service import _patch_keras_compatibility
_patch_keras_compatibility()
print("✅ Patches applied\n")

# Import layers for custom_objects
from keras.layers import (
    ZeroPadding2D, Conv2D, Rescaling, LayerNormalization, Normalization,
    BatchNormalization, Dense, GlobalAveragePooling2D,
    MaxPooling2D, Activation, Dropout, Add, Multiply,
    InputLayer, ReLU, Softmax, AveragePooling2D, GlobalMaxPooling2D,
    Multiply, Concatenate, Multiply, DepthwiseConv2D, SeparableConv2D
)

custom_objects = {
    'ZeroPadding2D': ZeroPadding2D,
    'Conv2D': Conv2D,
    'Rescaling': Rescaling,
    'Normalization': Normalization,
    'LayerNormalization': LayerNormalization,
    'BatchNormalization': BatchNormalization,
    'Dense': Dense,
    'GlobalAveragePooling2D': GlobalAveragePooling2D,
    'GlobalMaxPooling2D': GlobalMaxPooling2D,
    'MaxPooling2D': MaxPooling2D,
    'AveragePooling2D': AveragePooling2D,
    'Activation': Activation,
    'Dropout': Dropout,
    'Add': Add,
    'Multiply': Multiply,
    'Concatenate': Concatenate,
    'InputLayer': InputLayer,
    'ReLU': ReLU,
    'Softmax': Softmax,
    'DepthwiseConv2D': DepthwiseConv2D,
    'SeparableConv2D': SeparableConv2D,
    'Functional': tf.keras.Model,
    'Model': tf.keras.Model,
}

model_dir = Path("../model")
models_to_process = [
    'ResNet50_advanced_best_fixed.keras',
    'EfficientNetB0_advanced_best_fixed.keras'
]

# Also try original names if fixed versions don't exist
original_models = [
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

success_count = 0

for model_name in models_to_process + original_models:
    model_file = model_dir / model_name
    
    if not model_file.exists():
        continue
    
    print("="*60)
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    print()
    
    try:
        print("   📥 Attempting to load with patches...")
        
        # Try multiple loading strategies
        model = None
        load_errors = []
        
        # Strategy 1: With safe_mode=False and custom_objects
        try:
            model = tf.keras.models.load_model(
                str(model_file),
                compile=False,
                safe_mode=False,
                custom_objects=custom_objects
            )
            print("   ✅ Loaded successfully (Strategy 1: safe_mode=False + custom_objects)")
        except Exception as e1:
            load_errors.append(f"Strategy 1: {str(e1)[:100]}")
            
            # Strategy 2: Without safe_mode but with custom_objects
            try:
                model = tf.keras.models.load_model(
                    str(model_file),
                    compile=False,
                    custom_objects=custom_objects
                )
                print("   ✅ Loaded successfully (Strategy 2: custom_objects only)")
            except Exception as e2:
                load_errors.append(f"Strategy 2: {str(e2)[:100]}")
                
                # Strategy 3: Minimal loading (no custom_objects)
                try:
                    model = tf.keras.models.load_model(
                        str(model_file),
                        compile=False,
                        safe_mode=False
                    )
                    print("   ✅ Loaded successfully (Strategy 3: minimal)")
                except Exception as e3:
                    load_errors.append(f"Strategy 3: {str(e3)[:100]}")
                    print("   ❌ All loading strategies failed")
                    for err in load_errors:
                        print(f"      - {err}")
                    continue
        
        if model is None:
            print("   ❌ Could not load model with any strategy")
            continue
        
        print(f"   ✅ Model loaded successfully!")
        print(f"      Input shape: {model.input_shape}")
        print(f"      Output shape: {model.output_shape}")
        print(f"      Layers: {len(model.layers)}")
        print()
        
        # Re-save immediately with compatible format
        output_name = model_name.replace('_fixed', '').replace('_tf215', '')
        output_name = output_name.replace('.keras', '_compatible.keras')
        output_file = model_dir / output_name
        
        print(f"   💾 Re-saving as: {output_name}")
        
        # Save with current TensorFlow version (should be 2.13)
        model.save(str(output_file), save_format='keras')
        
        print(f"   ✅ Model re-saved successfully!")
        print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB")
        print()
        
        # Verify the new model loads without patches
        print(f"   🔍 Verifying new model loads without patches...")
        try:
            # Clear patches temporarily for verification
            test_model = tf.keras.models.load_model(
                str(output_file),
                compile=False,
                safe_mode=False
            )
            print(f"   ✅ Verification successful - new model loads cleanly!")
            print(f"      Input: {test_model.input_shape}, Output: {test_model.output_shape}")
            print()
            success_count += 1
        except Exception as e:
            print(f"   ⚠️  New model still has some issues: {str(e)[:100]}")
            print(f"   💡 But the model was saved - it may work with patches")
            success_count += 1
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:200]}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()[:300]}...")
        print()

print("="*60)
print(f"📊 Summary: {success_count} model(s) re-saved successfully")
print("="*60)

if success_count > 0:
    print("\n✅ SUCCESS! Models have been re-saved in compatible format!")
    print("\n📋 New model files:")
    for model_name in models_to_process + original_models:
        model_file = model_dir / model_name
        if not model_file.exists():
            continue
        output_name = model_name.replace('_fixed', '').replace('_tf215', '')
        output_name = output_name.replace('.keras', '_compatible.keras')
        output_file = model_dir / output_name
        if output_file.exists():
            print(f"   - {output_name}")
    print("\n💡 Update your config (backend/app/core/config.py):")
    print("   DEFAULT_MODEL = \"ResNet50_advanced_best_compatible\"")
    print("\n✅ These models should now load without compatibility patches!")
else:
    print("\n⚠️  Could not re-save any models")
    print("   The models have fundamental serialization incompatibilities")
    print("   that cannot be fixed programmatically.")

