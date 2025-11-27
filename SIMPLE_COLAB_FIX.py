"""
SIMPLE COLAB FIX - Copy this into a FRESH Colab notebook
Run in a completely fresh runtime (Factory reset first!)
"""

# ============================================================================
# CELL 1: Fix Dependencies (Run this FIRST - before any imports!)
# ============================================================================
"""
!pip uninstall -y numpy tensorflow ml_dtypes 2>/dev/null || true
!pip install "numpy<2.0" "numpy>=1.24.0"
!pip install "ml_dtypes>=0.5"
!pip install tensorflow==2.16.1

print("✅ Dependencies installed")
print("⚠️ RESTART RUNTIME NOW: Runtime → Restart runtime")
print("   Then run the next cell")
"""

# ============================================================================
# CELL 2: After Restart - Re-save Model (Run this AFTER restart)
# ============================================================================
"""
from google.colab import drive
drive.mount('/content/drive')

import tensorflow as tf
import os
import numpy as np

print(f"TensorFlow: {tf.__version__}")
print(f"NumPy: {np.__version__}")

# Find model
model_path = None
for root, dirs, files in os.walk('/content/drive/MyDrive'):
    for file in files:
        if 'DenseNet121' in file and file.endswith('.keras'):
            full_path = os.path.join(root, file)
            if 'REFINED' in file or os.path.getsize(full_path) / 1024 / 1024 > 75:
                print(f"Found: {full_path}")
                model_path = full_path
                break
    if model_path:
        break

if not model_path:
    model_path = "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_REFINED.keras"

output_file = model_path.replace('.keras', '_FIXED.keras')

# Custom loss
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    return bce * (tf.ones_like(y_true) + FP_weight)

# Load and re-save
print(f"\nLoading: {os.path.basename(model_path)}")
model = tf.keras.models.load_model(
    model_path,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print(f"✅ Loaded! Input: {model.input_shape}")

print(f"Re-saving...")
model.save(output_file)
print(f"✅ Saved: {os.path.basename(output_file)}")

# Verify
test_model = tf.keras.models.load_model(
    output_file,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print("✅ Verified!")

# Download
from google.colab import files
files.download(output_file)
print("✅ Download complete!")
"""

