#!/usr/bin/env python3
"""
Script to fix model loading by creating models without batch_shape in InputLayer
This works around the Keras version incompatibility issue
"""

import os
import sys
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
import json

print("🔧 Model Loading Fix Script")
print(f"TensorFlow version: {tf.__version__}")
print()

model_dir = Path(__file__).parent.parent / "model"
model_files = list(model_dir.glob("*_tf215.keras"))

if not model_files:
    print("❌ No _tf215.keras files found")
    sys.exit(1)

print(f"📦 Found {len(model_files)} model file(s)")
print()

for model_file in model_files:
    print(f"🔄 Processing: {model_file.name}")
    
    try:
        # Try to load model config directly and fix it
        print("   Reading model config...")
        
        # Load as SavedModel format first to inspect
        # For .keras files, we need to extract and modify the config.json
        
        # Try loading with custom InputLayer that ignores batch_shape
        from keras.src.layers.core.input_layer import InputLayer
        
        class CompatibleInputLayer(InputLayer):
            @classmethod
            def from_config(cls, config):
                # Remove batch_shape if present
                if 'batch_shape' in config:
                    print(f"   ⚠️  Removing batch_shape from InputLayer config")
                    config = config.copy()
                    del config['batch_shape']
                return super().from_config(config)
        
        custom_objects = {'InputLayer': CompatibleInputLayer}
        
        try:
            print("   Attempting to load with custom InputLayer...")
            model = tf.keras.models.load_model(
                str(model_file),
                compile=False,
                safe_mode=False,
                custom_objects=custom_objects
            )
            print(f"   ✅ Model loaded successfully!")
            
            # Save the fixed model
            output_name = model_file.stem.replace('_tf215', '') + '_fixed_loaded.keras'
            output_file = model_dir / output_name
            print(f"   💾 Saving fixed model: {output_name}")
            model.save(str(output_file))
            print(f"   ✅ Success!")
            
        except Exception as e:
            print(f"   ❌ Could not load: {str(e)[:200]}")
            print(f"   💡 Model may need manual conversion with TensorFlow 2.13")
        
        print()
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:200]}")
        print()

print("📝 Note: If models still don't load, you may need to:")
print("   1. Use TensorFlow 2.13 to re-save models")
print("   2. Or manually modify the model JSON config files")
print("   3. For testing, models don't need to load - API tests work without them")

