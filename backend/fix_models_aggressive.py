#!/usr/bin/env python3
"""
Aggressive model fixer - Applies all compatibility patches and fixes model files
"""

import tensorflow as tf
import os
import sys
import types
import json
import shutil
from pathlib import Path
import zipfile
import tempfile

print("🔧 Aggressive Model Fixer")
print(f"TensorFlow version: {tf.__version__}\n")

# Apply compatibility shim BEFORE anything else
if 'keras.src.models.functional' not in sys.modules:
    if 'keras.src' not in sys.modules:
        keras_src = types.ModuleType('keras.src')
        sys.modules['keras.src'] = keras_src
    else:
        keras_src = sys.modules['keras.src']
    
    if 'keras.src.models' not in sys.modules:
        keras_src.models = types.ModuleType('keras.src.models')
        sys.modules['keras.src.models'] = keras_src.models
    
    if 'keras.src.models.functional' not in sys.modules:
        keras_src.models.functional = types.ModuleType('keras.src.models.functional')
        keras_src.models.functional.Functional = tf.keras.Model
        sys.modules['keras.src.models.functional'] = keras_src.models.functional

# Apply our compatibility patches
print("📦 Applying compatibility patches...")
from app.services.model_service import _patch_keras_compatibility
_patch_keras_compatibility()
print("✅ Patches applied\n")

# Get model directory
script_dir = Path(__file__).parent
model_dir = script_dir.parent / "model"
os.chdir(model_dir)

models_to_fix = [
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

def fix_model_json(model_file: Path):
    """Fix model JSON config inside .keras file"""
    try:
        # .keras files are zip archives
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Extract the model
            with zipfile.ZipFile(model_file, 'r') as zip_ref:
                zip_ref.extractall(tmp_path)
            
            # Fix config.json
            config_file = tmp_path / "config.json"
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                
                # Fix the config recursively
                def fix_layer_config(layer):
                    if isinstance(layer, dict):
                        # Fix class_name if it's missing
                        if 'class_name' in layer and layer['class_name'] == 'Layer':
                            config_dict = layer.get('config', {})
                            
                            # Detect layer type from config
                            if 'filters' in config_dict and 'kernel_size' in config_dict:
                                layer['class_name'] = 'Conv2D'
                            elif 'padding' in config_dict and isinstance(config_dict['padding'], (list, tuple)):
                                layer['class_name'] = 'ZeroPadding2D'
                            elif 'scale' in config_dict and 'offset' in config_dict:
                                layer['class_name'] = 'Rescaling'
                            elif 'axis' in config_dict:
                                layer['class_name'] = 'LayerNormalization'
                        
                        # Fix batch_shape in config
                        if 'config' in layer and isinstance(layer['config'], dict):
                            config_dict = layer['config']
                            
                            # Remove batch_shape from InputLayer
                            if 'batch_shape' in config_dict:
                                batch_shape = config_dict.pop('batch_shape')
                                if 'input_shape' not in config_dict and batch_shape and len(batch_shape) > 1:
                                    config_dict['input_shape'] = batch_shape[1:]
                            
                            # Remove sparse and ragged
                            config_dict.pop('sparse', None)
                            config_dict.pop('ragged', None)
                            
                            # Fix dtype format
                            if 'dtype' in config_dict and isinstance(config_dict['dtype'], dict):
                                dtype_config = config_dict['dtype']
                                if 'config' in dtype_config and 'name' in dtype_config['config']:
                                    config_dict['dtype'] = dtype_config['config']['name']
                                elif dtype_config.get('class_name') == 'DTypePolicy':
                                    config_dict['dtype'] = 'float32'
                        
                        # Recursively fix nested structures
                        if 'layers' in layer:
                            for sublayer in layer['layers']:
                                fix_layer_config(sublayer)
                        if 'config' in layer and isinstance(layer['config'], dict):
                            if 'layers' in layer['config']:
                                for sublayer in layer['config']['layers']:
                                    fix_layer_config(sublayer)
                
                # Fix the model config
                if 'config' in config:
                    if 'layers' in config['config']:
                        for layer in config['config']['layers']:
                            fix_layer_config(layer)
                
                # Save fixed config
                with open(config_file, 'w') as f:
                    json.dump(config, f)
                
                # Repackage the model
                fixed_model = model_file.parent / f"{model_file.stem}_fixed_aggressive.keras"
                with zipfile.ZipFile(fixed_model, 'w', zipfile.ZIP_DEFLATED) as zip_out:
                    for file_path in tmp_path.rglob('*'):
                        if file_path.is_file():
                            arcname = file_path.relative_to(tmp_path)
                            zip_out.write(file_path, arcname)
                
                print(f"   ✅ Created fixed model: {fixed_model.name}")
                return fixed_model
            
    except Exception as e:
        print(f"   ⚠️  JSON fix failed: {str(e)[:100]}")
    
    return None

success_count = 0

for model_name in models_to_fix:
    model_file = Path(model_name)
    
    if not model_file.exists():
        print(f"⏭️  Skipping {model_name} (not found)")
        continue
    
    print(f"{'='*60}")
    print(f"🔄 Processing: {model_name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    
    try:
        # Create backup
        backup_file = model_file.with_suffix('.keras.backup')
        if not backup_file.exists():
            print(f"   💾 Creating backup...")
            shutil.copy2(model_file, backup_file)
        
        # Try fixing JSON config first
        print(f"   🔧 Attempting JSON config fix...")
        fixed_file = fix_model_json(model_file)
        
        # Try loading with comprehensive custom_objects
        print(f"   📥 Attempting to load...")
        
        # Import all common layers (try different import paths)
        try:
            from keras.layers import (
                ZeroPadding2D, Conv2D, Rescaling, LayerNormalization,
                BatchNormalization, Dense, GlobalAveragePooling2D,
                MaxPooling2D, Activation, Dropout, Add, Multiply,
                InputLayer, ReLU, Softmax
            )
        except ImportError:
            try:
                from tensorflow.keras.layers import (
                    ZeroPadding2D, Conv2D, Rescaling, LayerNormalization,
                    BatchNormalization, Dense, GlobalAveragePooling2D,
                    MaxPooling2D, Activation, Dropout, Add, Multiply,
                    InputLayer, ReLU, Softmax
                )
            except ImportError:
                from keras.src.layers import (
                    ZeroPadding2D, Conv2D, Rescaling, LayerNormalization,
                    BatchNormalization, Dense, GlobalAveragePooling2D,
                    MaxPooling2D, Activation, Dropout, Add, Multiply,
                    InputLayer, ReLU, Softmax
                )
        
        custom_objects = {
            'ZeroPadding2D': ZeroPadding2D,
            'Conv2D': Conv2D,
            'Rescaling': Rescaling,
            'LayerNormalization': LayerNormalization,
            'BatchNormalization': BatchNormalization,
            'Dense': Dense,
            'GlobalAveragePooling2D': GlobalAveragePooling2D,
            'MaxPooling2D': MaxPooling2D,
            'Activation': Activation,
            'Dropout': Dropout,
            'Add': Add,
            'Multiply': Multiply,
            'InputLayer': InputLayer,
            'ReLU': ReLU,
            'Softmax': Softmax,
            'Functional': tf.keras.Model,
            'Model': tf.keras.Model,
        }
        
        # Try loading original first
        model = None
        for attempt_file in [fixed_file, model_file]:
            if attempt_file is None or not attempt_file.exists():
                continue
            
            try:
                model = tf.keras.models.load_model(
                    str(attempt_file),
                    compile=False,
                    safe_mode=False,
                    custom_objects=custom_objects
                )
                print(f"   ✅ Model loaded successfully!")
                print(f"      Input: {model.input_shape}, Output: {model.output_shape}")
                break
            except Exception as e:
                error_msg = str(e)
                if attempt_file == fixed_file:
                    print(f"   ⚠️  Fixed version still failed: {error_msg[:80]}...")
                continue
        
        if model is None:
            print(f"   ❌ Could not load model with any method")
            continue
        
        # Re-save the model
        output_name = f"{model_file.stem}_working.keras"
        print(f"   💾 Re-saving as: {output_name}")
        model.save(output_name)
        print(f"   ✅ Successfully saved: {output_name}")
        print(f"      New size: {Path(output_name).stat().st_size / 1024 / 1024:.2f} MB")
        
        # Verify it loads without patches
        print(f"   🔍 Verifying saved model...")
        test_model = tf.keras.models.load_model(
            str(output_name),
            compile=False,
            safe_mode=False
        )
        print(f"   ✅ Verification successful!\n")
        
        success_count += 1
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:200]}\n")
        import traceback
        print(f"   Traceback: {traceback.format_exc()[:300]}...\n")

print(f"{'='*60}")
print(f"📊 Summary: {success_count}/{len(models_to_fix)} models fixed successfully")

if success_count > 0:
    print(f"\n✅ Success! Use these models:")
    print(f"   - ResNet50_advanced_best_tf215_working.keras")
    print(f"   - EfficientNetB0_advanced_best_tf215_working.keras")
    print(f"\n💡 Update config: DEFAULT_MODEL = \"ResNet50_advanced_best_tf215_working\"")

