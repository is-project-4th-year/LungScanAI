"""
CELL 2: Copy this into SECOND cell in Colab
Run this AFTER restarting runtime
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
            size_mb = os.path.getsize(full_path) / 1024 / 1024
            if 'REFINED' in file or size_mb > 75:
                print(f"Found: {full_path} ({size_mb:.2f} MB)")
                model_path = full_path
                break
    if model_path:
        break

if not model_path:
    model_path = "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_REFINED.keras"

output_file = model_path.replace('.keras', '_FIXED.keras')
print(f"\nInput: {os.path.basename(model_path)}")
print(f"Output: {os.path.basename(output_file)}")

# Custom loss
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    return bce * (tf.ones_like(y_true) + FP_weight)

# Load and re-save
print(f"\n📦 Loading model...")
model = tf.keras.models.load_model(
    model_path,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print(f"✅ Loaded! Input: {model.input_shape}, Output: {model.output_shape}")

print(f"\n💾 Re-saving...")
model.save(output_file)
print(f"✅ Saved: {os.path.basename(output_file)}")

# Verify
print(f"\n🧪 Verifying...")
test_model = tf.keras.models.load_model(
    output_file,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print("✅ Verified! Model works.")

# Download
print(f"\n📥 Downloading...")
from google.colab import files
files.download(output_file)
print("✅ Download complete!")
print(f"\n📝 Next: Copy the downloaded file to your project model/ folder")
