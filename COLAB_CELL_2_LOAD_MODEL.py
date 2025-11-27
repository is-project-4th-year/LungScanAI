"""
CELL 2: LOAD AND RE-SAVE MODEL
Run this AFTER restarting runtime and running CELL 1
"""

# ============================================================================
# CELL 2: LOAD AND RE-SAVE MODEL
# Run this AFTER restarting runtime
# ============================================================================

import tensorflow as tf
import numpy as np
import os

print("="*60)
print("  CELL 2: LOADING AND RE-SAVING MODEL")
print("="*60)

# Verify versions
print(f"\n✅ TensorFlow: {tf.__version__}")
print(f"✅ NumPy: {np.__version__}")
assert np.__version__.startswith('1.'), f"Wrong NumPy version! Got {np.__version__}, need < 2.0"

# Upload or find Model
print("\n📂 Model Location Options:")
print("   1. Upload from your local Downloads folder")
print("   2. Load from Google Drive")

print("\n🔍 Step 1: Checking for uploaded model in /content...")
model_path = None

# Check if model was already uploaded to /content
local_paths = [
    "/content/DenseNet121_HNM_STABILIZED.keras",
    "/content/DenseNet121_REFINED.keras",
    "/content/DenseNet121.keras",
]

for path in local_paths:
    if os.path.exists(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"✅ Found: {path} ({size_mb:.2f} MB)")
        model_path = path
        break

# If not found locally, ask user to upload
if not model_path:
    print("\n📤 Uploading model from your Downloads folder...")
    from google.colab import files
    
    print("   ⚠️ Please select your model file (DenseNet121_HNM_STABILIZED.keras) from the file picker")
    uploaded = files.upload()
    
    if not uploaded:
        print("❌ No file uploaded!")
        raise FileNotFoundError("Please upload your model file (.keras)")
    
    # Get the uploaded file path
    uploaded_filename = list(uploaded.keys())[0]
    model_path = f"/content/{uploaded_filename}"
    
    if not os.path.exists(model_path):
        # If uploaded to different location, find it
        for file in uploaded.keys():
            if file.endswith('.keras'):
                model_path = f"/content/{file}"
                break
    
    if os.path.exists(model_path):
        size_mb = os.path.getsize(model_path) / (1024 * 1024)
        print(f"✅ Uploaded: {model_path} ({size_mb:.2f} MB)")
    else:
        # Try searching /content directory
        print("🔍 Searching /content directory...")
        for root, dirs, files in os.walk('/content'):
            for file in files:
                if 'DenseNet121' in file and file.endswith('.keras'):
                    full_path = os.path.join(root, file)
                    size_mb = os.path.getsize(full_path) / (1024 * 1024)
                    if size_mb > 75:  # Model should be large
                        print(f"✅ Found: {full_path} ({size_mb:.2f} MB)")
                        model_path = full_path
                        break
            if model_path:
                break

# If still not found, try Google Drive as fallback
if not model_path:
    print("\n🔍 Step 2: Searching Google Drive (optional fallback)...")
    try:
        from google.colab import drive
        drive.mount('/content/drive', force_remount=False)
        
        search_paths = [
            "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_REFINED.keras",
            "/content/drive/MyDrive/LungScanAI/refine_checkpoints/DenseNet121_HNM_STABILIZED.keras",
            "/content/drive/MyDrive/DenseNet121_HNM_STABILIZED.keras",
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                size_mb = os.path.getsize(path) / (1024 * 1024)
                print(f"✅ Found in Drive: {path} ({size_mb:.2f} MB)")
                model_path = path
                break
    except:
        pass

if not model_path:
    print("❌ Model not found!")
    raise FileNotFoundError("Model not found. Please upload your model file or check Google Drive.")

# Save output to /content (always accessible)
output_file = "/content/DenseNet121_HNM_STABILIZED_FIXED.keras"

print(f"\n📂 Input:  {os.path.basename(model_path)}")
print(f"📂 Output: {os.path.basename(output_file)}")
print()

# Custom Loss Function
def cost_sensitive_binary_crossentropy(y_true, y_pred):
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    return bce * loss_weights

print("✅ Custom loss function defined")

# Load Model
print("\n" + "="*60)
print("  LOADING MODEL")
print("="*60)

model = tf.keras.models.load_model(
    model_path,
    custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
    compile=False
)
print(f"✅ Loaded! Input: {model.input_shape}, Output: {model.output_shape}")

# Re-save Model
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

