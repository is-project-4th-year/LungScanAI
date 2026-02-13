#!/usr/bin/env python3
"""
Script to re-save models in TensorFlow 2.15 compatible format.
This fixes compatibility issues with layer configurations.

Usage:
    cd backend
    source venv/bin/activate
    python fix_and_resave_models.py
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

print("🔧 Model Re-saving Script for TensorFlow 2.15 Compatibility")
print(f"TensorFlow version: {tf.__version__}\n")

# Get model directory (project root / model)
script_dir = Path(__file__).parent
project_root = script_dir.parent
model_dir = project_root / "model"

if not model_dir.exists():
    print(f"❌ Model directory not found: {model_dir}")
    sys.exit(1)

# Find model files
model_files = list(model_dir.glob("*.keras"))
print(f"📦 Found {len(model_files)} model file(s)\n")

if not model_files:
    print("⚠️ No .keras files found in model directory")
    sys.exit(1)

# Target models to fix
target_models = [
    "ResNet50_advanced_best_tf215.keras",
    "EfficientNetB0_advanced_best_tf215.keras"
]

success_count = 0
for model_file in model_files:
    # Only process target models
    if model_file.name not in target_models:
        print(f"⏭️  Skipping {model_file.name} (not in target list)")
        continue
    
    print(f"🔄 Processing: {model_file.name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        # Create backup
        backup_file = model_file.with_suffix('.keras.backup')
        if not backup_file.exists():
            print(f"   💾 Creating backup: {backup_file.name}")
            shutil.copy2(model_file, backup_file)
        
        # Try to load model
        print("   📥 Loading model...")
        try:
            # Apply compatibility patches before loading
            from app.services.model_service import _patch_keras_compatibility
            _patch_keras_compatibility()
            
            model = tf.keras.models.load_model(
                str(model_file),
                compile=False,
                safe_mode=False
            )
            print(f"   ✅ Model loaded successfully")
            print(f"      Input shape: {model.input_shape}")
            print(f"      Output shape: {model.output_shape}")
        except Exception as e:
            print(f"   ❌ Failed to load model: {str(e)[:100]}")
            print(f"   💡 This model may need manual conversion or a different approach")
            continue
        
        # Re-save the model
        output_file = model_file.with_name(f"{model_file.stem}_fixed_tf215.keras")
        print(f"   💾 Re-saving as: {output_file.name}")
        model.save(str(output_file), save_format='keras')
        print(f"   ✅ Successfully re-saved: {output_file.name}\n")
        
        success_count += 1
        
    except Exception as e:
        print(f"   ❌ Error processing {model_file.name}: {str(e)[:150]}")
        print(f"   💡 Try running with TensorFlow 2.13 or re-train the model\n")
        continue

print(f"\n{'='*60}")
print(f"✅ Successfully processed {success_count}/{len(target_models)} model(s)")
print(f"{'='*60}")

if success_count == 0:
    print("\n⚠️ No models were successfully re-saved.")
    print("💡 Recommendation:")
    print("   1. Use TensorFlow 2.13 to load and re-save models")
    print("   2. Or re-train models with TensorFlow 2.15")
    print("   3. For now, API will work but model inference will be limited")
else:
    print("\n✅ Models have been re-saved. Update DEFAULT_MODEL in config.py if needed:")
    for model_file in model_files:
        fixed_file = model_file.with_name(f"{model_file.stem}_fixed_tf215.keras")
        if fixed_file.exists():
            print(f"   DEFAULT_MODEL = \"{fixed_file.stem}\"")

