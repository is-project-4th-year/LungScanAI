"""
Complete script for Google Colab to load and re-save DenseNet121 model
Copy this entire script into a Colab notebook cell and run it
"""

# ============================================================================
# STEP 1: Mount Google Drive
# ============================================================================
from google.colab import drive
drive.mount('/content/drive')

# ============================================================================
# STEP 2: Install/Verify TensorFlow (if needed)
# ============================================================================
import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")

# If you need to install a specific version, uncomment:
# !pip install tensorflow==2.13.0
# Then restart runtime: Runtime → Restart runtime

# ============================================================================
# STEP 3: Setup Paths
# ============================================================================
import os
from pathlib import Path

# ⚠️ UPDATE THIS PATH to where your model is in Google Drive
MODEL_PATH_IN_DRIVE = "/content/drive/MyDrive/your_folder/DenseNet121_HNM_STABILIZED.keras"

# Output path (will save in same directory as input)
OUTPUT_DIR = os.path.dirname(MODEL_PATH_IN_DRIVE)
OUTPUT_MODEL_PATH = os.path.join(OUTPUT_DIR, "DenseNet121_HNM_STABILIZED_FIXED.keras")

print("="*60)
print("  Model Re-save Configuration")
print("="*60)
print(f"Input:  {MODEL_PATH_IN_DRIVE}")
print(f"Output: {OUTPUT_MODEL_PATH}")
print()

# Verify input file exists
if not os.path.exists(MODEL_PATH_IN_DRIVE):
    print(f"❌ ERROR: Model not found at: {MODEL_PATH_IN_DRIVE}")
    print("\n💡 To find your model, run:")
    print("   import os")
    print("   for root, dirs, files in os.walk('/content/drive/MyDrive'):")
    print("       for file in files:")
    print("           if 'DenseNet121' in file:")
    print("               print(os.path.join(root, file))")
    raise FileNotFoundError(f"Model not found: {MODEL_PATH_IN_DRIVE}")

file_size = os.path.getsize(MODEL_PATH_IN_DRIVE) / (1024 * 1024)
print(f"✅ Model found!")
print(f"   Size: {file_size:.2f} MB")
print()

# ============================================================================
# STEP 4: Define Custom Loss Function
# ============================================================================
print("📝 Defining custom loss function...")

def cost_sensitive_binary_crossentropy(y_true, y_pred):
    """
    Custom loss function required for loading the DenseNet121 model.
    This must match the exact function used during training.
    """
    y_true = tf.cast(y_true, tf.float32)
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    
    # The complex logic must match the original definition:
    FP_condition = tf.logical_and(tf.equal(y_true, 0), tf.greater(y_pred, 0.5))
    FP_weight = tf.cast(FP_condition, tf.float32) * 4.0
    loss_weights = tf.ones_like(y_true) + FP_weight
    
    return bce * loss_weights

print("✅ Custom loss function defined")
print()

# ============================================================================
# STEP 5: Load the Model
# ============================================================================
print("="*60)
print("  Loading Model")
print("="*60)
print(f"📦 Loading: {Path(MODEL_PATH_IN_DRIVE).name}")

try:
    # Try loading with multiple strategies
    loading_strategies = [
        # Strategy 1: Standard load
        {
            'custom_objects': {'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
            'compile': False,
        },
        # Strategy 2: With safe_mode=False
        {
            'custom_objects': {'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
            'compile': False,
            'safe_mode': False
        },
        # Strategy 3: With safe_mode=True
        {
            'custom_objects': {'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
            'compile': False,
            'safe_mode': True
        }
    ]
    
    model = None
    for i, strategy in enumerate(loading_strategies, 1):
        try:
            print(f"   Trying strategy {i}...")
            model = tf.keras.models.load_model(MODEL_PATH_IN_DRIVE, **strategy)
            print(f"   ✅ Strategy {i} succeeded!")
            break
        except Exception as e:
            print(f"   ❌ Strategy {i} failed: {str(e)[:100]}")
            if i == len(loading_strategies):
                raise
    
    if model is None:
        raise RuntimeError("All loading strategies failed")
    
    print(f"\n✅ Model loaded successfully!")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    print(f"   Total parameters: {model.count_params():,}")
    
except Exception as e:
    print(f"\n❌ ERROR: Failed to load model")
    print(f"   Error: {str(e)}")
    print("\n💡 Troubleshooting:")
    print("   1. Verify the custom loss function matches your training code")
    print("   2. Check if TensorFlow version matches training environment")
    print("   3. Ensure the model file is not corrupted")
    raise

print()

# ============================================================================
# STEP 6: Re-save the Model
# ============================================================================
print("="*60)
print("  Re-saving Model")
print("="*60)
print(f"💾 Saving to: {Path(OUTPUT_MODEL_PATH).name}")

# Create output directory if needed
os.makedirs(OUTPUT_DIR, exist_ok=True)

try:
    model.save(OUTPUT_MODEL_PATH)
    
    # Verify saved file
    if os.path.exists(OUTPUT_MODEL_PATH):
        new_size = os.path.getsize(OUTPUT_MODEL_PATH) / (1024 * 1024)
        print(f"✅ Model re-saved successfully!")
        print(f"   File: {Path(OUTPUT_MODEL_PATH).name}")
        print(f"   Size: {new_size:.2f} MB")
    else:
        raise FileNotFoundError("Saved file not found")
        
except Exception as e:
    print(f"❌ ERROR: Failed to save model")
    print(f"   Error: {str(e)}")
    raise

print()

# ============================================================================
# STEP 7: Verify the New Model
# ============================================================================
print("="*60)
print("  Verifying New Model")
print("="*60)
print("🧪 Testing the re-saved model...")

try:
    # Load the new model
    test_model = tf.keras.models.load_model(
        OUTPUT_MODEL_PATH,
        custom_objects={'cost_sensitive_binary_crossentropy': cost_sensitive_binary_crossentropy},
        compile=False
    )
    
    print(f"✅ New model loads successfully!")
    print(f"   Input shape: {test_model.input_shape}")
    print(f"   Output shape: {test_model.output_shape}")
    
    # Test with dummy input
    print("   Testing with dummy input...")
    dummy_input = np.random.random((1, 256, 256, 3)).astype(np.float32)
    prediction = test_model.predict(dummy_input, verbose=0)
    print(f"   Prediction shape: {prediction.shape}")
    print(f"   Prediction range: [{prediction.min():.4f}, {prediction.max():.4f}]")
    print(f"   ✅ Model is working correctly!")
    
except Exception as e:
    print(f"❌ ERROR: New model verification failed")
    print(f"   Error: {str(e)}")
    raise

print()

# ============================================================================
# STEP 8: Download (Optional)
# ============================================================================
print("="*60)
print("  Download Options")
print("="*60)
print(f"✅ Model saved to Google Drive: {OUTPUT_MODEL_PATH}")
print()
print("To download the model:")
print("  1. Go to Google Drive and find the file")
print("  2. Right-click → Download")
print()
print("Or use this code to download directly:")
print("  from google.colab import files")
print(f"  files.download('{OUTPUT_MODEL_PATH}')")

# Uncomment to auto-download:
# from google.colab import files
# files.download(OUTPUT_MODEL_PATH)
# print("✅ Download started!")

print()
print("="*60)
print("  ✅ RE-SAVE COMPLETE!")
print("="*60)
print()
print("📝 Next steps:")
print("   1. Download the file from Google Drive")
print("   2. Copy it to your project: model/DenseNet121_HNM_STABILIZED.keras")
print("   3. Restart your backend server")
print("   4. Test: python -c \"from app.services.densenet121_service import get_densenet121_service; service = get_densenet121_service()\"")
print()

