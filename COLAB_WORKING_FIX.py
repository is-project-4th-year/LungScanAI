"""
WORKING FIX: Copy this ENTIRE script into ONE Colab cell

⚠️ CRITICAL: RESTART RUNTIME FIRST!
1. Runtime → Restart runtime
2. Then run this script

This uninstalls JAX first (which locks ml_dtypes 0.3.2)
"""

# Check if NumPy 2.x is already loaded (will fail if it is)
try:
    import numpy as np_check
    if not np_check.__version__.startswith('1.'):
        print("⚠️ WARNING: NumPy 2.x is already loaded!")
        print("⚠️ You MUST restart runtime (Runtime → Restart runtime) before running this script!")
        raise RuntimeError("Please restart runtime first!")
except (ImportError, NameError):
    pass

import subprocess
import sys

print("="*60)
print("  FIXING DEPENDENCIES - Uninstalling JAX First")
print("="*60)

# STEP 1: Uninstall JAX and everything (JAX locks ml_dtypes!)
print("\n1️⃣ Uninstalling JAX, TensorFlow, NumPy, ml_dtypes...")
subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "jax", "jaxlib", "tensorflow", "tensorflow-macos", "numpy", "ml_dtypes"], 
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("   ✅ Uninstalled")

# STEP 2: Install NumPy < 2.0
print("\n2️⃣ Installing NumPy < 2.0...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0", "--quiet", "--force-reinstall", "--no-deps"])
print("   ✅ NumPy installed")

# STEP 3: Install ml_dtypes >= 0.5 (WITHOUT dependencies to avoid conflicts)
print("\n3️⃣ Installing ml_dtypes >= 0.5 (no deps)...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "ml_dtypes>=0.5", "--quiet", "--force-reinstall", "--no-deps"])
print("   ✅ ml_dtypes installed")

# STEP 4: Verify ml_dtypes
print("\n4️⃣ Verifying ml_dtypes version...")
import importlib.util
spec = importlib.util.find_spec("ml_dtypes")
if spec:
    import ml_dtypes
    ml_version = ml_dtypes.__version__
    print(f"   ml_dtypes version: {ml_version}")
    version_parts = tuple(map(int, ml_version.split('.')))
    if version_parts < (0, 5):
        print("   ⚠️ Still < 0.5! Forcing upgrade...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "--no-deps", "ml_dtypes==0.6.1", "--quiet"])
        import importlib
        importlib.reload(ml_dtypes)
        print(f"   ✅ Upgraded to: {ml_dtypes.__version__}")

# STEP 5: Install TensorFlow (will install JAX but with correct ml_dtypes)
print("\n5️⃣ Installing TensorFlow 2.16.1...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1", "--quiet"])
print("   ✅ TensorFlow installed")

# Force reload NumPy to ensure new version is used
print("\n6️⃣ Forcing NumPy reload...")
if 'numpy' in sys.modules:
    import importlib
    del sys.modules['numpy']
    del sys.modules['numpy.core']
    del sys.modules['numpy.core._multiarray_umath']
    # Clear any cached numpy
    for key in list(sys.modules.keys()):
        if key.startswith('numpy'):
            del sys.modules[key]

print("   ✅ NumPy modules cleared")

print("\n" + "="*60)
print("✅ DEPENDENCIES FIXED!")
print("="*60)
print()

# ============================================================================
# NOW IMPORT (should work now)
# ============================================================================
print("Importing packages...")
import numpy as np
print(f"   NumPy version: {np.__version__}")
assert np.__version__.startswith('1.'), f"Wrong NumPy version! Got {np.__version__}, need < 2.0"

import tensorflow as tf
import os

print(f"✅ TensorFlow: {tf.__version__}")
print(f"✅ NumPy: {np.__version__}")
print()

# ============================================================================
# Mount Drive
# ============================================================================
from google.colab import drive
drive.mount('/content/drive', force_remount=True)
print()

# ============================================================================
# Find Model
# ============================================================================
print("🔍 Searching for model in Google Drive...")
model_path = None

search_paths = [
    "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_REFINED.keras",
    "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_HNM_STABILIZED.keras",
]

for path in search_paths:
    if os.path.exists(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"✅ Found: {path} ({size_mb:.2f} MB)")
        model_path = path
        break

if not model_path:
    for root, dirs, files in os.walk('/content/drive/MyDrive'):
        for file in files:
            if 'DenseNet121' in file and file.endswith('.keras'):
                full_path = os.path.join(root, file)
                size_mb = os.path.getsize(full_path) / (1024 * 1024)
                if 'REFINED' in file or size_mb > 75:
                    print(f"✅ Found: {full_path} ({size_mb:.2f} MB)")
                    model_path = full_path
                    break
        if model_path:
            break

if not model_path:
    print("❌ Model not found!")
    raise FileNotFoundError("Model not found in Google Drive")

output_dir = os.path.dirname(model_path)
output_file = os.path.join(output_dir, "DenseNet121_HNM_STABILIZED_FIXED.keras")

print(f"\n📂 Input:  {os.path.basename(model_path)}")
print(f"📂 Output: {os.path.basename(output_file)}")
print()

# ============================================================================
# Custom Loss Function
# ============================================================================
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")

# ============================================================================
# Load and Re-save Model
# ============================================================================
print("\n" + "="*60)
print("  LOADING MODEL")
print("="*60)

model = tf.keras.models.load_model(
    model_path,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print(f"✅ Loaded! Input: {model.input_shape}, Output: {model.output_shape}")

print("\n" + "="*60)
print("  RE-SAVING MODEL")
print("="*60)

model.save(output_file)
new_size = os.path.getsize(output_file) / (1024 * 1024)
print(f"✅ Saved: {os.path.basename(output_file)} ({new_size:.2f} MB)")

# Verify
print("\n" + "="*60)
print("  VERIFICATION")
print("="*60)

test_model = tf.keras.models.load_model(
    output_file,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print("✅ Verified! Model works.")

# Download
print("\n" + "="*60)
print("  DOWNLOAD")
print("="*60)

from google.colab import files
files.download(output_file)

print("\n" + "="*60)
print("  ✅ SUCCESS! Model downloaded!")
print("="*60)
print("\n📝 Next: Copy to your project model/ folder")

