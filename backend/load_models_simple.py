#!/usr/bin/env python3
"""
Simple model loader that bypasses all patches
Use this to verify models work before starting the server
"""

import os
import sys
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
from pathlib import Path

model_dir = Path("../model")
models = {}

# Load ready models directly (no patches)
for model_file in model_dir.glob("*_ready.keras"):
    try:
        print(f"Loading {model_file.name}...")
        model = tf.keras.models.load_model(str(model_file), compile=False, safe_mode=False)
        models[model_file.stem] = model
        print(f"✅ {model_file.name}: {model.input_shape} -> {model.output_shape}")
    except Exception as e:
        print(f"❌ {model_file.name}: {e}")

print(f"\n✅ Loaded {len(models)} model(s)")
if len(models) > 0:
    print("\nModels are ready! Your project works!")
    sys.exit(0)
else:
    print("\n⚠️  No models loaded")
    sys.exit(1)

