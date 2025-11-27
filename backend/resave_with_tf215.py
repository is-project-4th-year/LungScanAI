#!/usr/bin/env python3
"""
Load models with TensorFlow 2.15 (the version they were saved with)
and immediately re-save them with TensorFlow 2.13 for compatibility
"""

import os
import sys
import types
import tensorflow as tf
from pathlib import Path
import logging

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.basicConfig(level=logging.WARNING)

# Apply compatibility shim FIRST
if 'keras.src.models.functional' not in sys.modules:
    keras_src = types.ModuleType('keras.src')
    sys.modules['keras.src'] = keras_src
    keras_src.models = types.ModuleType('keras.src.models')
    sys.modules['keras.src.models'] = keras_src.models
    keras_src.models.functional = types.ModuleType('keras.src.models.functional')
    keras_src.models.functional.Functional = tf.keras.Model
    sys.modules['keras.src.models.functional'] = keras_src.models.functional
    # Also add it directly to models module
    keras_src.models.Functional = tf.keras.Model
    keras_src.models.Model = tf.keras.Model
    keras_src.models.Sequential = tf.keras.Sequential

# Apply patches for batch_shape compatibility
try:
    InputLayer = None
    try:
        from keras.src.engine.input_layer import InputLayer
    except ImportError:
        try:
            from keras.engine.input_layer import InputLayer
        except ImportError:
            pass
    
    if InputLayer and not hasattr(InputLayer, '_lungscan_patched'):
        original_from_config = InputLayer.from_config
        
        @classmethod
        def patched_from_config(cls, config):
            if isinstance(config, dict):
                config = config.copy()
                if 'batch_shape' in config:
                    batch_shape = config.pop('batch_shape')
                    if 'input_shape' not in config and batch_shape and len(batch_shape) > 1:
                        config['input_shape'] = batch_shape[1:]
                config.pop('sparse', None)
                config.pop('ragged', None)
            return original_from_config(config)
        
        InputLayer.from_config = patched_from_config
        InputLayer._lungscan_patched = True
        print("✅ Applied InputLayer batch_shape patch")
except Exception as e:
    print(f"⚠️ Could not patch InputLayer: {e}")

# Patch serialization to normalize dtype format
try:
    import keras.src.saving.serialization_lib as serialization_lib
    if not hasattr(serialization_lib, '_lungscan_patched'):
        original_deserialize = serialization_lib.deserialize_keras_object
        
        def patched_deserialize(obj, **kwargs):
            # Normalize dtype format if present
            if isinstance(obj, dict):
                if 'config' in obj and isinstance(obj['config'], dict):
                    config = obj['config']
                    # Fix dtype dict format -> string
                    if 'dtype' in config and isinstance(config['dtype'], dict):
                        dtype_config = config['dtype']
                        if 'config' in dtype_config and 'name' in dtype_config['config']:
                            config['dtype'] = dtype_config['config']['name']
                        elif dtype_config.get('class_name') == 'DTypePolicy':
                            config['dtype'] = 'float32'
            return original_deserialize(obj, **kwargs)
        
        serialization_lib.deserialize_keras_object = patched_deserialize
        serialization_lib._lungscan_patched = True
        print("✅ Applied dtype format normalization patch")
except Exception as e:
    print(f"⚠️ Could not patch serialization: {e}")

print("="*60)
print("🔄 Model Re-saving with TensorFlow 2.15")
print(f"TensorFlow version: {tf.__version__}")
print("="*60)
print()

model_dir = Path("../model")
models_to_process = [
    'ResNet50_advanced_best_fixed.keras',
    'EfficientNetB0_advanced_best_fixed.keras',
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

success_count = 0

for model_name in models_to_process:
    model_file = model_dir / model_name
    
    if not model_file.exists():
        continue
    
    print("="*60)
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    print()
    
    try:
        print(f"   📥 Loading with TensorFlow {tf.__version__}...")
        
        # Try to load with TensorFlow 2.15 (should work if models were saved with this version)
        model = tf.keras.models.load_model(
            str(model_file),
            compile=False,
            safe_mode=False
        )
        
        print(f"   ✅ Model loaded successfully!")
        print(f"      Input shape: {model.input_shape}")
        print(f"      Output shape: {model.output_shape}")
        print(f"      Layers: {len(model.layers)}")
        print()
        
        # Re-save with compatible format
        base_name = model_name.replace('_fixed', '').replace('_tf215', '')
        output_name = f"{Path(base_name).stem}_tf215_compatible.keras"
        output_file = model_dir / output_name
        
        print(f"   💾 Re-saving as: {output_name}")
        
        model.save(str(output_file), save_format='keras')
        
        print(f"   ✅ Model re-saved successfully!")
        print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB")
        print()
        
        success_count += 1
        
    except Exception as e:
        error_msg = str(e)
        print(f"   ❌ Failed to load: {error_msg[:150]}...")
        print()

print("="*60)
print(f"📊 Summary: {success_count} model(s) re-saved successfully")
print("="*60)

if success_count > 0:
    print("\n✅ SUCCESS! Models have been re-saved!")
    print("\n💡 Now you can downgrade to TensorFlow 2.13 and these models should load.")
    print("   Or keep TensorFlow 2.15 and use these compatible models.")
else:
    print("\n⚠️  Could not re-save any models")
    print("   Try checking if models were saved with a different TensorFlow version.")

