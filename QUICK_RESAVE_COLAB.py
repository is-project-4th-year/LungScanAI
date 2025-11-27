"""
QUICK SCRIPT FOR GOOGLE COLAB - Copy this entire cell into Colab
Handles runtime disconnection by saving directly to Google Drive
"""

# ============================================================================
# STEP 1: Mount Google Drive (re-authenticate if runtime disconnected)
# ============================================================================
from google.colab import drive
drive.mount('/content/drive')

# ============================================================================
# STEP 2: Find Your Model (if you don't know the exact path)
# ============================================================================
import os

# Search for the model file
print("🔍 Searching for DenseNet121 model in Google Drive...")
model_path = None
for root, dirs, files in os.walk('/content/drive/MyDrive'):
    for file in files:
        if 'DenseNet121' in file and file.endswith('.keras'):
            found_path = os.path.join(root, file)
            size_mb = os.path.getsize(found_path) / (1024 * 1024)
            print(f"✅ Found: {found_path}")
            print(f"   Size: {size_mb:.2f} MB")
            model_path = found_path
            break
    if model_path:
        break

if not model_path:
    print("❌ Model not found! Please check Google Drive or update the path manually.")
    print("\n💡 To set path manually, update MODEL_PATH_IN_DRIVE below")
    # UPDATE THIS if the search didn't find it:
    model_path = "/content/drive/MyDrive/your_folder/DenseNet121_HNM_STABILIZED.keras"

# ============================================================================
# STEP 3: Verify/Install TensorFlow (use available version in Colab)
# ============================================================================
# Colab typically has TensorFlow 2.16+ pre-installed
# Newer versions are backward compatible with TensorFlow 2.15.0 backend
import subprocess
import sys

print("\n📦 Checking TensorFlow installation...")
try:
    import tensorflow as tf
    tf_version = tf.__version__
    print(f"✅ TensorFlow {tf_version} is already installed")
except ImportError:
    print("⚠️ TensorFlow not found. Installing latest version...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow"])
    import tensorflow as tf
    tf_version = tf.__version__
    print(f"✅ Installed TensorFlow {tf_version}")

print(f"📦 TensorFlow version: {tf_version}")
print(f"📦 Python version: {__import__('sys').version.split()[0]}")

import numpy as np
from pathlib import Path

# Set output path (save in same directory)
output_dir = os.path.dirname(model_path)
output_file = os.path.join(output_dir, "DenseNet121_HNM_STABILIZED_FIXED.keras")

print(f"\n📂 Input:  {Path(model_path).name}")
print(f"📂 Output: {Path(output_file).name}")
print()

# ============================================================================
# STEP 4: Define Custom Loss Function (REQUIRED)
# ============================================================================
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    """Custom loss function - MUST match your training code exactly"""
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")
print()

# ============================================================================
# STEP 5: Load Model (Multiple Strategies)
# ============================================================================
print("="*60)
print("  LOADING MODEL")
print("="*60)

model = None
strategies = [
    {'custom_objects': {'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy}, 'compile': False},
    {'custom_objects': {'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy}, 'compile': False, 'safe_mode': False},
]

for i, strategy in enumerate(strategies, 1):
    try:
        print(f"Strategy {i}: Loading model...")
        model = tf.keras.models.load_model(model_path, **strategy)
        print(f"✅ Strategy {i} succeeded!")
        break
    except Exception as e:
        print(f"❌ Strategy {i} failed: {str(e)[:150]}")
        if i == len(strategies):
            print("\n💡 If all strategies fail, you may need to:")
            print("   1. Use the exact TensorFlow version from training")
            print("   2. Re-save from your original training code")
            raise

print(f"\n✅ Model loaded!")
print(f"   Input: {model.input_shape}")
print(f"   Output: {model.output_shape}")
print()

# ============================================================================
# STEP 6: Re-save Model (SAVES TO DRIVE - Persists after disconnect!)
# ============================================================================
print("="*60)
print("  RE-SAVING MODEL")
print("="*60)
print(f"💾 Saving to Google Drive...")

os.makedirs(output_dir, exist_ok=True)
model.save(output_file)

new_size = os.path.getsize(output_file) / (1024 * 1024)
print(f"✅ Saved: {Path(output_file).name}")
print(f"   Size: {new_size:.2f} MB")
print(f"   Location: {output_dir}")
print()
print("💡 File is saved in Google Drive - it will persist even if runtime disconnects!")
print()

# ============================================================================
# STEP 7: Verify New Model Works
# ============================================================================
print("="*60)
print("  VERIFICATION")
print("="*60)
print("🧪 Testing new model...")

test_model = tf.keras.models.load_model(
    output_file,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)

print(f"✅ New model loads successfully!")
print(f"   Input: {test_model.input_shape}")
print(f"   Output: {test_model.output_shape}")

# Quick inference test
dummy = np.random.random((1, 256, 256, 3)).astype(np.float32)
pred = test_model.predict(dummy, verbose=0)
print(f"   Test prediction: {pred[0][0]:.4f}")
print(f"✅ Model is fully functional!")
print()

# ============================================================================
# STEP 8: Download Option
# ============================================================================
print("="*60)
print("  DOWNLOAD")
print("="*60)
print("📥 To download the fixed model:")
print(f"   1. Find it in Google Drive: {output_dir}")
print(f"   2. Right-click → Download")
print()
print("Or uncomment this line to auto-download:")
print("   from google.colab import files")
print(f"   files.download('{output_file}')")

# Uncomment next 2 lines to auto-download:
# from google.colab import files
# files.download(output_file)

print()
print("="*60)
print("  ✅ SUCCESS! Model is ready to use!")
print("="*60)
print()
print("📝 Next steps:")
print("   1. Download the file from Google Drive")
print("   2. Copy to your project: model/DenseNet121_HNM_STABILIZED.keras")
print("   3. Restart your backend server")

