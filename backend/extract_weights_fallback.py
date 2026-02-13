#!/usr/bin/env python3
"""
Alternative approach: Try to extract weights from corrupted model file
and load them into a fresh DenseNet121 architecture.

This is a fallback if the model cannot be loaded normally.
"""

import sys
from pathlib import Path
import tensorflow as tf
import numpy as np
import zipfile
import json
import h5py

# Add backend to path
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(backend_dir))

print("=" * 70)
print("  DenseNet121 Weight Extraction Tool")
print("=" * 70)
print()

model_path = project_root / "model" / "DenseNet121_HNM_STABILIZED.keras"
print(f"📁 Model file: {model_path}")
print()

if not model_path.exists():
    print("❌ Model file not found!")
    sys.exit(1)

# Check if it's a .keras file (which is a ZIP archive)
print("🔍 Inspecting model file structure...")
print()

try:
    with zipfile.ZipFile(model_path, 'r') as zip_ref:
        file_list = zip_ref.namelist()
        print(f"✅ Model is a ZIP archive with {len(file_list)} files")
        print()
        
        # Look for weights file
        weights_file = None
        config_file = None
        
        for f in file_list:
            if 'weights' in f.lower() and f.endswith('.h5'):
                weights_file = f
            elif 'config.json' in f.lower() or 'metadata.json' in f.lower():
                config_file = f
        
        print("📋 Important files found:")
        if weights_file:
            print(f"   ✅ Weights file: {weights_file}")
        else:
            print(f"   ❌ Weights file: Not found")
        
        if config_file:
            print(f"   ✅ Config file: {config_file}")
        else:
            print(f"   ❌ Config file: Not found")
        print()
        
        # Try to read config to understand architecture
        if config_file:
            try:
                with zip_ref.open(config_file) as f:
                    config_data = json.load(f)
                    print("📝 Model configuration:")
                    print(f"   Model type: {config_data.get('class_name', 'Unknown')}")
                    if 'config' in config_data:
                        layers = config_data['config'].get('layers', [])
                        print(f"   Number of layers: {len(layers)}")
                        print()
            except Exception as e:
                print(f"   ⚠️ Could not read config: {e}")
                print()
        
        # Try to extract weights
        if weights_file:
            print("🔄 Attempting to extract weights...")
            print("   ⚠️ WARNING: This requires a fresh DenseNet121 architecture.")
            print("   You need the exact architecture code from your training.")
            print()
            
            # Extract weights to temp location
            temp_weights = project_root / "model" / "extracted_weights.h5"
            with zip_ref.open(weights_file) as source:
                with open(temp_weights, 'wb') as target:
                    target.write(source.read())
            
            print(f"✅ Weights extracted to: {temp_weights}")
            print()
            print("💡 NEXT STEPS:")
            print()
            print("   To use these weights, you need to:")
            print("   1. Recreate the DenseNet121 architecture from your training code")
            print("   2. Load the weights:")
            print(f"      >>> model.load_weights('{temp_weights}')")
            print("   3. Save the new model:")
            print("      >>> model.save('model/DenseNet121_FIXED.keras')")
            print()
            print("   ⚠️ IMPORTANT: The architecture must match exactly!")
            print()
        else:
            print("❌ Cannot extract weights - weights file not found in archive")
            print()
            print("💡 ALTERNATIVE:")
            print("   The model file structure suggests it may be too corrupted.")
            print("   You will need to:")
            print("   1. Get the model from the ORIGINAL training environment")
            print("   2. Re-save it there before transferring to your project")
            print()
            
except zipfile.BadZipFile:
    print("❌ Model file is not a valid ZIP archive!")
    print("   The .keras file may be corrupted.")
    print()
    print("💡 SOLUTION:")
    print("   You need to get a fresh copy of the model from the original")
    print("   training environment and re-save it before transferring.")
    print()
except Exception as e:
    print(f"❌ Error inspecting model: {e}")
    print()
    import traceback
    traceback.print_exc()
    print()

print("=" * 70)
print("  SUMMARY")
print("=" * 70)
print()
print("The model file has deep serialization issues that cannot be fixed")
print("with runtime patches or simple re-saving in a different environment.")
print()
print("✅ Your options:")
print()
print("   1. BEST: Get the model from the ORIGINAL training environment")
print("      - Load it there (it should work in the training environment)")
print("      - Re-save it there")
print("      - Transfer the newly saved file")
print()
print("   2. FALLBACK: Extract weights and rebuild architecture")
print("      - Requires your exact training code")
print("      - Load weights into fresh architecture")
print("      - Save the new model")
print()
print("   3. DOCUMENTATION: Document as known limitation")
print("      - Backend works for all other features")
print("      - Model inference unavailable until fixed")
print("      - Shows robust error handling")
print()

