"""
CELL 1: Copy this into FIRST cell in a NEW Colab notebook
No factory reset needed - just create a NEW notebook!
"""

# Fix dependencies FIRST - before any imports!
# This MUST be in the FIRST cell before importing TensorFlow

import subprocess
import sys

print("🔧 Fixing dependencies...")

# Uninstall incompatible packages
print("   Uninstalling old packages...")
subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "numpy", "tensorflow", "ml_dtypes"], 
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Install compatible NumPy FIRST
print("   Installing NumPy < 2.0...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0"])

# Install ml_dtypes
print("   Installing ml_dtypes...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "ml_dtypes>=0.5"])

# Install TensorFlow 2.16.1
print("   Installing TensorFlow 2.16.1...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1"])

print("\n✅ Dependencies installed!")
print("⚠️ IMPORTANT: RESTART RUNTIME NOW!")
print("   Click: Runtime → Restart runtime")
print("   Then run the next cell (COLAB_CELL_2.py)")
