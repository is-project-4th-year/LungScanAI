"""
2-CELL FIX FOR COLAB: Split into TWO cells to handle NumPy caching

CELL 1: Install dependencies (run first, then RESTART RUNTIME)
CELL 2: Load and re-save model (run after restart)

⚠️ CRITICAL: After CELL 1, go to Runtime → Restart runtime
"""

# ============================================================================
# CELL 1: INSTALL DEPENDENCIES
# Run this FIRST, then RESTART RUNTIME, then run CELL 2
# ============================================================================

import subprocess
import sys

print("="*60)
print("  CELL 1: INSTALLING DEPENDENCIES")
print("="*60)

# Uninstall JAX and everything
print("\n1️⃣ Uninstalling JAX, TensorFlow, NumPy, ml_dtypes...")
subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "jax", "jaxlib", "tensorflow", "tensorflow-macos", "numpy", "ml_dtypes"], 
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("   ✅ Uninstalled")

# Install NumPy < 2.0
print("\n2️⃣ Installing NumPy < 2.0...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy<2.0", "numpy>=1.24.0", "--quiet", "--force-reinstall", "--no-deps"])
print("   ✅ NumPy installed")

# Install ml_dtypes >= 0.5
print("\n3️⃣ Installing ml_dtypes >= 0.5 (no deps)...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "ml_dtypes>=0.5", "--quiet", "--force-reinstall", "--no-deps"])
print("   ✅ ml_dtypes installed")

# Install TensorFlow
print("\n4️⃣ Installing TensorFlow 2.16.1...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "tensorflow==2.16.1", "--quiet"])
print("   ✅ TensorFlow installed")

# Verify
print("\n5️⃣ Verifying versions...")
subprocess.check_call([sys.executable, "-m", "pip", "show", "numpy"], stdout=sys.stdout)
subprocess.check_call([sys.executable, "-m", "pip", "show", "ml_dtypes"], stdout=sys.stdout)

print("\n" + "="*60)
print("✅ CELL 1 COMPLETE!")
print("="*60)
print("\n⚠️ CRITICAL: Now go to Runtime → Restart runtime")
print("⚠️ Then run CELL 2 below")
print("="*60)

