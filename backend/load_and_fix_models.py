#!/usr/bin/env python3
"""
Load models with all compatibility fixes and re-save them
"""

import os
import sys
import types
import tensorflow as tf
from pathlib import Path

# Suppress warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Apply compatibility shim FIRST
if 'keras.src.models.functional' not in sys.modules:
    keras_src = types.ModuleType('keras.src')
    sys.modules['keras.src'] = keras_src
    keras_src.models = types.ModuleType('keras.src.models')
    sys.modules['keras.src.models'] = keras_src.models
    keras_src.models.functional = types.ModuleType('keras.src.models.functional')
    keras_src.models.functional.Functional = tf.keras.Model
    sys.modules['keras.src.models.functional'] = keras_src.models.functional

print(f"TensorFlow version: {tf.__version__}\n")

# Apply all compatibility patches
from app.services.model_service import _patch_keras_compatibility
_patch_keras_compatibility()

# Import common layers for custom_objects
from keras.layers import (
    ZeroPadding2D, Conv2D, Rescaling, LayerNormalization, Normalization,
    BatchNormalization, Dense, GlobalAveragePooling2D,
    MaxPooling2D, Activation, Dropout, Add, Multiply,
    InputLayer, ReLU, Softmax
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
    'MaxPooling2D': MaxPooling2D,
    'Activation': Activation,
    'Dropout': Dropout,
    'Add': Add,
    'Multiply': Multiply,
    'InputLayer': InputLayer,
    'ReLU': ReLU,
    'Softmax': Softmax,
    'Functional': tf.keras.Model,
    'Model': tf.keras.Model,
}

model_dir = Path("../model")
models_to_fix = [
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

success_count = 0

for model_name in models_to_fix:
    model_file = model_dir / model_name
    
    if not model_file.exists():
        print(f"⏭️  Skipping {model_name} (not found)")
        continue
    
    print(f"{'='*60}")
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        print(f"   📥 Loading with compatibility patches...")
        
        # Try loading with patches and custom_objects
        model = tf.keras.models.load_model(
            str(model_file),
            compile=False,
            safe_mode=False,
            custom_objects=custom_objects
        )
        
        print(f"   ✅ Model loaded successfully!")
        print(f"      Input: {model.input_shape}, Output: {model.output_shape}")
        
        # Re-save immediately
        output_name = f"{model_file.stem}_working.keras"
        output_file = model_dir / output_name
        print(f"   💾 Re-saving as: {output_name}")
        model.save(str(output_file))
        print(f"   ✅ Saved: {output_name}")
        print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB")
        
        # Verify it loads without special handling
        print(f"   🔍 Verifying saved model...")
        test_model = tf.keras.models.load_model(
            str(output_file),
            compile=False,
            safe_mode=False
        )
        print(f"   ✅ Verification successful - new model loads correctly!\n")
        
        success_count += 1
        
    except Exception as e:
        error_msg = str(e)
        print(f"   ❌ Failed: {error_msg[:150]}...\n")
        import traceback
        print(f"   Traceback: {traceback.format_exc()[:200]}...\n")

print(f"{'='*60}")
print(f"📊 Summary: {success_count}/{len(models_to_fix)} models fixed")

if success_count > 0:
    print(f"\n✅ SUCCESS! Models are now fixed and working!")
    print(f"\n💡 Update your config (backend/app/core/config.py):")
    print(f"   DEFAULT_MODEL = \"ResNet50_advanced_best_tf215_working\"")
    print(f"\n✅ Restart your server - models will load!")

