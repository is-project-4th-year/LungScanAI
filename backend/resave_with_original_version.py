#!/usr/bin/env python3
"""
Attempt to re-save models by trying different TensorFlow versions.
Since models were saved with an older version, we need to match that version.
"""

import os
import sys
import subprocess
from pathlib import Path

print("🔧 Model Re-saving Script - Multi-Version Approach")
print("This script will try different TensorFlow versions to load and re-save your models\n")

model_dir = Path(__file__).parent.parent / "model"
target_models = [
    "ResNet50_advanced_best_tf215.keras",
    "EfficientNetB0_advanced_best_tf215.keras"
]

# TensorFlow versions to try (in order)
tf_versions = [
    "2.12.0",  # Older version that might work
    "2.11.0",  # Even older
    "2.10.0",  # Older still
]

print("💡 Strategy:")
print("   1. Try loading models with different TensorFlow versions")
print("   2. Once loaded, re-save immediately")
print("   3. Then upgrade to TensorFlow 2.13/2.15 and verify\n")

print("⚠️  IMPORTANT: This requires installing/uninstalling TensorFlow multiple times")
print("   This will take several minutes.\n")

response = input("Continue? (yes/no): ")
if response.lower() != 'yes':
    print("Cancelled.")
    sys.exit(0)

venv_path = Path(__file__).parent / "venv"
pip_cmd = f"{venv_path}/bin/pip"

for tf_version in tf_versions:
    print(f"\n{'='*60}")
    print(f"Trying TensorFlow {tf_version}")
    print(f"{'='*60}\n")
    
    # Install TensorFlow version
    print(f"📦 Installing TensorFlow {tf_version}...")
    result = subprocess.run(
        [pip_cmd, "install", f"tensorflow=={tf_version}", "--quiet"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ Failed to install TensorFlow {tf_version}")
        continue
    
    print(f"✅ TensorFlow {tf_version} installed")
    
    # Try loading and re-saving each model
    for model_name in target_models:
        model_file = model_dir / model_name
        if not model_file.exists():
            continue
        
        print(f"\n🔄 Processing: {model_name}")
        
        # Create a Python script to load and re-save
        script_content = f"""
import tensorflow as tf
import sys
from pathlib import Path

model_dir = Path("{model_dir}")
model_file = model_dir / "{model_name}"
output_file = model_dir / "{model_name.replace('.keras', '_resaved.keras')}"

try:
    print(f"   📥 Loading model...")
    model = tf.keras.models.load_model(str(model_file), compile=False, safe_mode=False)
    print(f"   ✅ Loaded! Input: {{model.input_shape}}, Output: {{model.output_shape}}")
    
    print(f"   💾 Re-saving...")
    model.save(str(output_file), save_format='keras')
    print(f"   ✅ Re-saved as: {output_file.name}")
    print("SUCCESS")
except Exception as e:
    print(f"   ❌ Failed: {{str(e)[:150]}}")
    print("FAILED")
    sys.exit(1)
"""
        
        # Run the script
        result = subprocess.run(
            [f"{venv_path}/bin/python", "-c", script_content],
            capture_output=True,
            text=True
        )
        
        print(result.stdout)
        if result.returncode == 0 and "SUCCESS" in result.stdout:
            print(f"   ✅ Successfully re-saved with TensorFlow {tf_version}!")
            
            # Verify it loads with TensorFlow 2.13
            print(f"   🔍 Verifying with TensorFlow 2.13...")
            
            # Install TF 2.13 temporarily for verification
            subprocess.run([pip_cmd, "install", "tensorflow==2.13.0", "--quiet"], 
                         capture_output=True)
            
            verify_script = f"""
import tensorflow as tf
from pathlib import Path
model_file = Path("{output_file}")
try:
    model = tf.keras.models.load_model(str(model_file), compile=False)
    print("   ✅ Verified - new model loads with TensorFlow 2.13!")
except Exception as e:
    print(f"   ⚠️  Warning: New model may have issues: {{str(e)[:100]}}")
"""
            subprocess.run([f"{venv_path}/bin/python", "-c", verify_script],
                          capture_output=True, text=True)
            break
    
    # If we succeeded, we can stop
    output_files = [model_dir / m.replace('.keras', '_resaved.keras') for m in target_models]
    if all(f.exists() for f in output_files):
        print(f"\n✅ All models successfully re-saved!")
        break

print(f"\n{'='*60}")
print(f"📊 Final Summary")
print(f"{'='*60}")

# Check results
for model_name in target_models:
    resaved_file = model_dir / model_name.replace('.keras', '_resaved.keras')
    if resaved_file.exists():
        print(f"✅ {model_name} → {resaved_file.name}")
    else:
        print(f"❌ {model_name} - Failed to re-save")

print(f"\n💡 Next steps:")
print(f"   1. If models were re-saved, update config:")
print(f"      DEFAULT_MODEL = \"ResNet50_advanced_best_tf215_resaved\"")
print(f"   2. Install your preferred TensorFlow version:")
print(f"      pip install tensorflow==2.13.0")
print(f"   3. Restart your server")

