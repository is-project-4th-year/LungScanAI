"""
PRE-INSTALLATION FIX: Run this FIRST in Colab
This fixes all dependencies BEFORE importing TensorFlow
Run this, then RESTART RUNTIME, then run FINAL_RESAVE_SCRIPT.py
"""

print("🔧 PRE-INSTALLATION FIX")
print("=" * 60)
print("This script fixes NumPy and dependencies BEFORE TensorFlow")
print("Run this FIRST, then RESTART RUNTIME")
print("=" * 60)

import subprocess
import sys

# Step 1: Uninstall conflicting packages
print("\n📦 Step 1: Uninstalling conflicting packages...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "numpy", "ml_dtypes", "tensorflow"], 
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("   ✅ Removed old packages")
except:
    pass

# Step 2: Install compatible NumPy FIRST (before anything else)
print("\n📦 Step 2: Installing compatible NumPy (< 2.0)...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0"], 
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print("   ✅ NumPy < 2.0 installed")

# Step 3: Install ml_dtypes
print("\n📦 Step 3: Installing ml_dtypes >= 0.5...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "ml_dtypes>=0.5"], 
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print("   ✅ ml_dtypes installed")

# Step 4: Install TensorFlow 2.16.1
print("\n📦 Step 4: Installing TensorFlow 2.16.1...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"], 
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print("   ✅ TensorFlow 2.16.1 installed")

print("\n" + "=" * 60)
print("✅ PRE-INSTALLATION COMPLETE!")
print("=" * 60)
print("\n⚠️  IMPORTANT: RESTART RUNTIME NOW!")
print("   Click: Runtime → Restart runtime")
print("\n📝 After restart, run FINAL_RESAVE_SCRIPT.py")
print("=" * 60)

