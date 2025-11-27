#!/usr/bin/env python3
"""
Attempt to reconstruct DenseNet121 model from extracted weights.
This builds a fresh architecture and loads the saved weights.
"""

import sys
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, applications

# Add backend to path
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(backend_dir))

print("=" * 70)
print("  DenseNet121 Model Reconstruction Tool")
print("=" * 70)
print()

weights_path = project_root / "model" / "extracted_weights.h5"
output_path = project_root / "model" / "DenseNet121_RECONSTRUCTED.keras"

if not weights_path.exists():
    print(f"❌ Weights file not found: {weights_path}")
    print()
    print("💡 Run this first:")
    print("   python backend/extract_weights_fallback.py")
    print()
    sys.exit(1)

print(f"📁 Weights file: {weights_path}")
print(f"📁 Output file: {output_path}")
print()

# Build DenseNet121 architecture
print("🏗️  Building fresh DenseNet121 architecture...")
print()

try:
    # Create DenseNet121 base (without top for transfer learning)
    base_model = applications.DenseNet121(
        weights=None,  # No ImageNet weights - we'll load custom weights
        include_top=False,
        input_shape=(256, 256, 3),
        pooling='avg'  # Global average pooling
    )
    
    # Add custom classification head (for binary classification)
    inputs = keras.Input(shape=(256, 256, 3))
    x = base_model(inputs, training=False)
    outputs = layers.Dense(1, activation='sigmoid', name='predictions')(x)
    
    # Create the model
    model = keras.Model(inputs=inputs, outputs=outputs)
    
    print("✅ Architecture built")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    print(f"   Total layers: {len(model.layers)}")
    print()
    
    # Try to load weights
    print("🔄 Attempting to load weights...")
    print("   ⚠️  This may fail if architecture doesn't match exactly")
    print()
    
    try:
        model.load_weights(str(weights_path), by_name=True, skip_mismatch=True)
        print("✅ Weights loaded successfully (with skip_mismatch=True)")
        print()
        
        # Save the reconstructed model
        print("💾 Saving reconstructed model...")
        model.save(str(output_path), save_format='keras')
        print(f"✅ Model saved to: {output_path}")
        print()
        
        print("=" * 70)
        print("  ✅ SUCCESS: Model reconstructed!")
        print("=" * 70)
        print()
        print("📋 NEXT STEPS:")
        print()
        print(f"   1. Replace the old model with the new one:")
        print(f"      mv {output_path} {project_root / 'model' / 'DenseNet121_HNM_STABILIZED.keras'}")
        print()
        print("   2. Restart your backend server")
        print()
        print("   3. Test the model:")
        print("      python backend/check_model_loading.py")
        print()
        print("⚠️  NOTE: If the architecture doesn't match exactly, some weights")
        print("   may not have loaded. You should test the model performance.")
        print()
        
    except Exception as e:
        print(f"❌ Failed to load weights: {e}")
        print()
        print("💡 The architecture likely doesn't match your training model.")
        print("   You need the EXACT architecture code from your training notebook.")
        print()
        print("   Options:")
        print("   1. Get the architecture code from your training notebook")
        print("   2. Build the model using that exact code")
        print("   3. Load the weights into that architecture")
        print()
        
        import traceback
        traceback.print_exc()
        print()
        
except Exception as e:
    print(f"❌ Failed to build architecture: {e}")
    print()
    import traceback
    traceback.print_exc()
    print()
    sys.exit(1)

