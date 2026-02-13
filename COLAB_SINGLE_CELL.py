"""
SINGLE CELL SOLUTION: Copy this into ONE cell in a NEW Colab notebook
This installs everything and re-saves the model in one go!
Create a NEW notebook, paste this, and run it!
"""

# ============================================================================
# STEP 1: Install Dependencies (no restart needed if fresh notebook!)
# ============================================================================
import subprocess
import sys

print("🔧 Installing compatible dependencies...")

# CRITICAL: Uninstall JAX first (it locks ml_dtypes 0.3.2)
print("   Uninstalling JAX and old packages...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "jax", "jaxlib", "tensorflow", "numpy", "ml_dtypes"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
except:
    pass

# Install compatible versions in correct order
print("   Installing NumPy < 2.0...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0", "--quiet", "--force-reinstall"])

print("   Installing ml_dtypes >= 0.5...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "ml_dtypes>=0.5", "--quiet", "--force-reinstall", "--no-deps"])

print("   Installing TensorFlow 2.16.1...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1", "--quiet"])

# Verify ml_dtypes version
import importlib.util
spec = importlib.util.find_spec("ml_dtypes")
if spec:
    import ml_dtypes
    ml_version = ml_dtypes.__version__
    print(f"   ml_dtypes version: {ml_version}")
    if tuple(map(int, ml_version.split('.'))) < (0, 5):
        print("   ⚠️ ml_dtypes still < 0.5, forcing upgrade...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "--no-deps", "ml_dtypes>=0.5", "--quiet"])

print("✅ Dependencies installed!")
print()

# ============================================================================
# STEP 2: Mount Drive
# ============================================================================
from google.colab import drive
drive.mount('/content/drive')
print()

# ============================================================================
# STEP 3: Import (now safe - NumPy < 2.0 is installed)
# ============================================================================
import tensorflow as tf
import os
import numpy as np

print(f"✅ TensorFlow: {tf.__version__}")
print(f"✅ NumPy: {np.__version__}")
print()

# ============================================================================
# STEP 4: Find Model
# ============================================================================
print("🔍 Searching for model in Google Drive...")
model_path = None

# Check common locations first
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

# Search recursively if not found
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
    print("❌ Model not found in Google Drive!")
    print("   Please upload it to Drive or set model_path manually")
    raise FileNotFoundError("Model not found")

output_dir = os.path.dirname(model_path)
output_file = os.path.join(output_dir, "DenseNet121_HNM_STABILIZED_FIXED.keras")

print(f"\n📂 Input:  {os.path.basename(model_path)}")
print(f"📂 Output: {os.path.basename(output_file)}")
print()

# ============================================================================
# STEP 5: Define Custom Loss Function
# ============================================================================
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    """Custom loss function - REQUIRED"""
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")

# ============================================================================
# STEP 6: Load and Re-save Model
# ============================================================================
print("\n" + "="*60)
print("  LOADING MODEL")
print("="*60)
print(f"📦 Loading: {os.path.basename(model_path)}")

try:
    model = tf.keras.models.load_model(
        model_path,
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False
    )
    print(f"✅ Model loaded successfully!")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
except Exception as e:
    print(f"❌ Failed to load model: {type(e).__name__}")
    print(f"   Error: {str(e)[:300]}")
    raise

# ============================================================================
# STEP 7: Re-save Model
# ============================================================================
print("\n" + "="*60)
print("  RE-SAVING MODEL")
print("="*60)
print(f"💾 Re-saving with TensorFlow {tf.__version__}...")

try:
    model.save(output_file)
    new_size = os.path.getsize(output_file) / (1024 * 1024)
    print(f"✅ Model re-saved successfully!")
    print(f"   File: {os.path.basename(output_file)}")
    print(f"   Size: {new_size:.2f} MB")
except Exception as e:
    print(f"❌ Failed to save: {str(e)[:300]}")
    raise

# ============================================================================
# STEP 8: Verify New Model
# ============================================================================
print("\n" + "="*60)
print("  VERIFICATION")
print("="*60)
print("🧪 Testing new model...")

try:
    test_model = tf.keras.models.load_model(
        output_file,
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False
    )
    
    print(f"✅ New model loads successfully!")
    print(f"   Input: {test_model.input_shape}")
    print(f"   Output: {test_model.output_shape}")
    
    # Test prediction
    dummy = np.random.random((1, 256, 256, 3)).astype(np.float32)
    pred = test_model.predict(dummy, verbose=0)
    print(f"   Test prediction: {pred[0][0]:.4f}")
    print(f"✅ Model is fully functional!")
except Exception as e:
    print(f"❌ Verification failed: {str(e)[:300]}")
    raise

# ============================================================================
# STEP 9: Download
# ============================================================================
print("\n" + "="*60)
print("  DOWNLOAD")
print("="*60)
print("📥 Downloading model...")

from google.colab import files
files.download(output_file)

print("\n" + "="*60)
print("  ✅ SUCCESS! Model downloaded!")
print("="*60)
print("\n📝 Next steps:")
print("   1. Copy the downloaded file to your project: model/DenseNet121_HNM_STABILIZED.keras")
print("   2. Test with your backend")
print("   3. Restart your backend server")

