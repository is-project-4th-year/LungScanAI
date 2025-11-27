#!/usr/bin/env python3
"""
Load models in a completely clean context (no patches) and save them again
This creates models that load without any compatibility patches
"""

import os
import sys

# Don't import anything that applies patches
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
from pathlib import Path

print("="*60)
print("🔄 Loading Models in Clean Context")
print(f"TensorFlow version: {tf.__version__}")
print("="*60)
print()

model_dir = Path("../model")
models_to_load = [
    'ResNet50_advanced_best_final.keras',
    'EfficientNetB0_advanced_best_final.keras'
]

success_count = 0

for model_name in models_to_load:
    model_file = model_dir / model_name
    
    if not model_file.exists():
        continue
    
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        print(f"   📥 Loading...")
        model = tf.keras.models.load_model(str(model_file), compile=False, safe_mode=False)
        
        print(f"   ✅ Loaded successfully!")
        print(f"      Input: {model.input_shape}, Output: {model.output_shape}")
        
        # Save immediately (will be clean serialization)
        output_name = model_name.replace('_final', '_ready')
        output_file = model_dir / output_name
        
        print(f"   💾 Saving as: {output_name}")
        model.save(str(output_file), save_format='keras')
        
        print(f"   ✅ Saved successfully!")
        print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB\n")
        
        success_count += 1
        
    except Exception as e:
        print(f"   ❌ Failed: {str(e)[:150]}...\n")

print("="*60)
print(f"📊 Summary: {success_count}/{len(models_to_load)} models ready")
print("="*60)

if success_count > 0:
    print("\n✅ SUCCESS! Models are ready to use!")
    print("\n💡 Update config:")
    print("   DEFAULT_MODEL = \"ResNet50_advanced_best_ready\"")

