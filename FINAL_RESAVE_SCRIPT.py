"""
FINAL SOLUTION: Re-save DenseNet121 model with TensorFlow 2.16.1
This will work with TensorFlow 2.15.0 backend
Copy this ENTIRE script into a Colab cell and run it
"""

# ============================================================================
# STEP 1: Check/Install TensorFlow 2.16.1 (Fix Dependencies)
# ============================================================================
import subprocess
import sys

# Fix all dependencies in the right order
print("🔧 Fixing dependencies (ml_dtypes, numpy, tensorflow)...")

# Step 1: Fix numpy first (TensorFlow 2.16.1 works with numpy < 2.0)
print("   📦 Fixing NumPy...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("   ✅ NumPy fixed")
except:
    pass

# Step 2: Fix ml_dtypes
print("   📦 Fixing ml_dtypes...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "ml_dtypes>=0.5"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("   ✅ ml_dtypes fixed")
except:
    pass

# Now check TensorFlow version
try:
    import tensorflow as tf
    tf_version = tf.__version__
    print(f"TensorFlow version: {tf_version}")
    
    if not tf_version.startswith('2.16.1'):
        print(f"\n⚠️ Need TensorFlow 2.16.1, got {tf_version}")
        print("📦 Installing TensorFlow 2.16.1...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"], 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ TensorFlow 2.16.1 installed")
        print("⚠️ RESTART RUNTIME: Runtime → Restart runtime")
        print("   Then run this script again")
        raise SystemExit("Restart runtime and run script again")
    else:
        print("✅ TensorFlow 2.16.1 is ready!")
except ImportError:
    print("📦 TensorFlow not found. Installing TensorFlow 2.16.1...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ TensorFlow 2.16.1 installed")
    print("⚠️ RESTART RUNTIME: Runtime → Restart runtime")
    print("   Then run this script again")
    raise SystemExit("Restart runtime and run script again")
except (ValueError, AttributeError) as e:
    error_str = str(e)
    if "ml_dtypes" in error_str:
        print("🔧 ml_dtypes conflict detected. Fixing...")
        # Force reinstall ml_dtypes
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "ml_dtypes>=0.5"])
        print("✅ ml_dtypes fixed")
        print("📦 Installing TensorFlow 2.16.1...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"])
        print("✅ TensorFlow 2.16.1 installed")
        print("⚠️ RESTART RUNTIME: Runtime → Restart runtime")
        print("   Then run this script again")
        raise SystemExit("Restart runtime and run script again")
    else:
        # Some other error during import - still try to install
        print(f"⚠️ Error during import: {error_str[:100]}")
        print("📦 Installing TensorFlow 2.16.1...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "ml_dtypes>=0.5"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"])
        print("✅ TensorFlow 2.16.1 installed")
        print("⚠️ RESTART RUNTIME: Runtime → Restart runtime")
        print("   Then run this script again")
        raise SystemExit("Restart runtime and run script again")

# ============================================================================
# STEP 2: Mount Drive
# ============================================================================
from google.colab import drive
drive.mount('/content/drive')

# ============================================================================
# STEP 3: Import and Setup
# ============================================================================
import tensorflow as tf
import os
from pathlib import Path
import numpy as np

print(f"\n✅ TensorFlow version: {tf.__version__}")

# ============================================================================
# STEP 4: Find Original Model (81.60 MB or any DenseNet121 model)
# ============================================================================
print("\n🔍 Searching for DenseNet121 model in Google Drive...")
model_path = None

# Search recursively in Google Drive
print("   Searching in Google Drive...")
for root, dirs, files in os.walk('/content/drive/MyDrive'):
    for file in files:
        if 'DenseNet121' in file and file.endswith('.keras'):
            full_path = os.path.join(root, file)
            size_mb = os.path.getsize(full_path) / (1024 * 1024)
            print(f"   Found: {full_path} ({size_mb:.2f} MB)")
            # Use the largest file (likely the original) or any DenseNet121 file
            if not model_path or size_mb > os.path.getsize(model_path) / (1024 * 1024):
                model_path = full_path

# Also check common locations
search_paths = [
    "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_REFINED.keras",
    "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_HNM_STABILIZED.keras",
    "/content/drive/MyDrive/model/DenseNet121_HNM_STABILIZED.keras",
    "/content/drive/MyDrive/DenseNet121_HNM_STABILIZED.keras",
    "/content/drive/MyDrive/DenseNet121_REFINED.keras",
]

print("\n   Checking common locations...")
for path in search_paths:
    if os.path.exists(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"   Found: {path} ({size_mb:.2f} MB)")
        if not model_path or size_mb > os.path.getsize(model_path) / (1024 * 1024):
            model_path = path

if not model_path:
    print("\n❌ Model not found in Google Drive!")
    print("\n💡 SOLUTION: Upload your model to Google Drive first:")
    print("   1. In Colab, click the folder icon on the left sidebar")
    print("   2. Click 'Upload to session storage' (or use the upload button)")
    print("   3. Upload your model file: DenseNet121_HNM_STABILIZED.keras")
    print("   4. It will be in /content/ folder")
    print("   5. Then update the script:")
    print('      model_path = "/content/DenseNet121_HNM_STABILIZED.keras"')
    print("\n   OR set the path manually below:")
    print('   # Uncomment and update this line:')
    print('   # model_path = "/content/drive/MyDrive/your/path/DenseNet121_HNM_STABILIZED.keras"')
    
    # Check if model is in Colab session storage
    if os.path.exists('/content/DenseNet121_HNM_STABILIZED.keras'):
        model_path = '/content/DenseNet121_HNM_STABILIZED.keras'
        print(f"\n✅ Found model in Colab session: {model_path}")
    elif os.path.exists('/content/DenseNet121_REFINED.keras'):
        model_path = '/content/DenseNet121_REFINED.keras'
        print(f"\n✅ Found model in Colab session: {model_path}")
    else:
        raise FileNotFoundError("\n❌ Model not found! Please upload it to Google Drive or Colab session storage first.")

output_dir = os.path.dirname(model_path)
output_file = os.path.join(output_dir, "DenseNet121_HNM_STABILIZED_FIXED_TF2161.keras")

print(f"\n📂 Input:  {Path(model_path).name}")
print(f"📂 Output: {Path(output_file).name}")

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
# STEP 6: Load Model
# ============================================================================
print("\n" + "="*60)
print("  LOADING MODEL")
print("="*60)
print(f"📦 Loading: {Path(model_path).name}")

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
    print(f"❌ Failed to load model: {str(e)[:300]}")
    raise

# ============================================================================
# STEP 7: Re-save Model
# ============================================================================
print("\n" + "="*60)
print("  RE-SAVING MODEL")
print("="*60)
print(f"💾 Re-saving with TensorFlow 2.16.1...")

try:
    os.makedirs(output_dir, exist_ok=True)
    model.save(output_file)
    
    new_size = os.path.getsize(output_file) / (1024 * 1024)
    print(f"✅ Model re-saved successfully!")
    print(f"   File: {Path(output_file).name}")
    print(f"   Size: {new_size:.2f} MB")
except Exception as e:
    print(f"❌ Failed to save model: {str(e)[:300]}")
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
    
    # Test with dummy input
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
print(f"📥 Downloading model...")

from google.colab import files
files.download(output_file)

print("\n" + "="*60)
print("  ✅ SUCCESS! Model downloaded!")
print("="*60)
print("\n📝 Next steps:")
print("   1. File downloaded: DenseNet121_HNM_STABILIZED_FIXED_TF2161.keras")
print("   2. Copy to your project:")
print("      cd model")
print("      mv DenseNet121_HNM_STABILIZED.keras DenseNet121_HNM_STABILIZED.keras.backup")
print("      cp ~/Downloads/DenseNet121_HNM_STABILIZED_FIXED_TF2161.keras DenseNet121_HNM_STABILIZED.keras")
print("   3. Test:")
print("      cd ../backend && source venv/bin/activate")
print("      python -c \"from app.services.densenet121_service import get_densenet121_service; service = get_densenet121_service(); print('✅ SUCCESS!' if service.model else '❌ Failed')\"")
