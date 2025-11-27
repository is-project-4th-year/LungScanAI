#!/usr/bin/env python3
"""
Re-save models script - Loads models and immediately re-saves them in compatible format.
Usage: First install a TensorFlow version that can load your models, then run this script.
"""

import tensorflow as tf
import os
import sys
import types
import shutil
from pathlib import Path

# Apply compatibility shim BEFORE importing anything else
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

print("🔧 Model Re-saving Script")
print(f"TensorFlow version: {tf.__version__}\n")

# Change to model directory
script_dir = Path(__file__).parent
model_dir = script_dir.parent / "model"
os.chdir(model_dir)

models_to_resave = [
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

print(f"📂 Model directory: {model_dir}\n")

for model_name in models_to_resave:
    model_file = Path(model_name)
    
    if not model_file.exists():
        print(f"⏭️  Skipping {model_name} (not found)")
        continue
    
    print(f"{'='*60}")
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        # Create backup
        backup_file = model_file.with_suffix('.keras.backup')
        if not backup_file.exists():
            print(f"   💾 Creating backup: {backup_file.name}")
            shutil.copy2(model_file, backup_file)
        
        # Load model
        print(f"   📥 Loading model...")
        model = tf.keras.models.load_model(str(model_file), compile=False)
        print(f"   ✅ Loaded! Input: {model.input_shape}, Output: {model.output_shape}")
        
        # Re-save immediately
        output_name = model_name.replace('.keras', '_resaved.keras')
        print(f"   💾 Re-saving as: {output_name}")
        model.save(output_name)
        print(f"   ✅ Saved: {output_name}")
        print(f"      New size: {Path(output_name).stat().st_size / 1024 / 1024:.2f} MB\n")
        
    except Exception as e:
        print(f"   ❌ Failed: {str(e)[:200]}\n")
        print(f"   💡 Try installing a different TensorFlow version:")
        print(f"      pip install tensorflow==2.12.0")
        print(f"      OR")
        print(f"      pip install tensorflow==2.11.0")
        print(f"      OR")
        print(f"      pip install tensorflow==2.10.0")
        print()

print(f"{'='*60}")
print(f"✅ Done!")
print(f"{'='*60}")
print(f"\n💡 Next steps:")
print(f"   1. Test if re-saved models work with TensorFlow 2.13:")
print(f"      pip install tensorflow==2.13.0")
print(f"      python -c \"import tensorflow as tf; model = tf.keras.models.load_model('model/ResNet50_advanced_best_tf215_resaved.keras', compile=False); print('✅ Works!')\"")
print(f"   2. Update config (backend/app/core/config.py):")
print(f"      DEFAULT_MODEL = \"ResNet50_advanced_best_tf215_resaved\"")
print(f"   3. Restart your server!")
