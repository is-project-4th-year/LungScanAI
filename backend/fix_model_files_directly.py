#!/usr/bin/env python3
"""
Directly fix model JSON config files and re-save them
"""

import json
import zipfile
import shutil
from pathlib import Path
import tempfile
import tensorflow as tf

print(f"TensorFlow version: {tf.__version__}\n")

model_dir = Path("../model")
models_to_fix = [
    'ResNet50_advanced_best_tf215.keras',
    'EfficientNetB0_advanced_best_tf215.keras'
]

def fix_layer_config(layer, depth=0):
    """Recursively fix layer config"""
    if not isinstance(layer, dict):
        return layer
    
    layer = layer.copy()
    
    # Fix class_name issues
    if 'class_name' in layer and layer['class_name'] == 'Layer':
        config_dict = layer.get('config', {})
        layer_name = config_dict.get('name', '').lower()
        
        # Detect layer type from config parameters
        if 'filters' in config_dict and 'kernel_size' in config_dict:
            layer['class_name'] = 'Conv2D'
            layer['module'] = 'keras.layers'
        elif 'padding' in config_dict:
            layer['class_name'] = 'ZeroPadding2D'
            layer['module'] = 'keras.layers'
        elif 'scale' in config_dict and 'offset' in config_dict:
            layer['class_name'] = 'Rescaling'
            layer['module'] = 'keras.layers'
        elif 'axis' in config_dict:
            layer['class_name'] = 'Normalization'
            layer['module'] = 'keras.layers'
    
    # Fix config dict
    if 'config' in layer and isinstance(layer['config'], dict):
        config = layer['config'].copy()
        
        # Remove batch_shape from InputLayer
        if 'batch_shape' in config:
            batch_shape = config.pop('batch_shape')
            if 'input_shape' not in config and batch_shape and len(batch_shape) > 1:
                config['input_shape'] = batch_shape[1:]
        
        # Remove sparse and ragged
        config.pop('sparse', None)
        config.pop('ragged', None)
        
        # Fix dtype format
        if 'dtype' in config and isinstance(config['dtype'], dict):
            dtype_config = config['dtype']
            if 'config' in dtype_config and 'name' in dtype_config['config']:
                config['dtype'] = dtype_config['config']['name']
            elif dtype_config.get('class_name') == 'DTypePolicy':
                config['dtype'] = 'float32'
        
        # Fix padding format for ZeroPadding2D
        if layer.get('class_name') == 'ZeroPadding2D' and 'padding' in config:
            pad = config['padding']
            if isinstance(pad, list) and len(pad) == 2:
                if isinstance(pad[0], list) and isinstance(pad[1], list):
                    if pad[0] == pad[1] and len(pad[0]) == 2:
                        config['padding'] = [pad[0][0], pad[0][1]]
                    else:
                        config['padding'] = pad
        
        # Fix axis format for Normalization
        if layer.get('class_name') == 'Normalization' and 'axis' in config:
            if isinstance(config['axis'], list):
                config['axis'] = config['axis']
        
        layer['config'] = config
    
    # Fix module reference for Functional
    if layer.get('class_name') == 'Functional':
        layer['module'] = 'keras.engine.functional'
    
    # Recursively fix nested layers
    if 'layers' in layer:
        layer['layers'] = [fix_layer_config(l, depth+1) for l in layer['layers']]
    elif 'config' in layer and isinstance(layer['config'], dict):
        if 'layers' in layer['config']:
            layer['config']['layers'] = [fix_layer_config(l, depth+1) for l in layer['config']['layers']]
    
    return layer

success_count = 0

for model_name in models_to_fix:
    model_file = model_dir / model_name
    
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
        
        # Extract and fix config
        print(f"   🔧 Extracting and fixing config.json...")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Extract
            with zipfile.ZipFile(model_file, 'r') as zip_ref:
                zip_ref.extractall(tmp_path)
            
            # Fix config.json
            config_file = tmp_path / "config.json"
            if not config_file.exists():
                print(f"   ❌ config.json not found")
                continue
            
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Fix the config
            print(f"   🔧 Fixing layer configurations...")
            config = fix_layer_config(config)
            
            # Save fixed config
            with open(config_file, 'w') as f:
                json.dump(config, f)
            
            # Repackage
            output_file = model_dir / f"{model_file.stem}_fixed.keras"
            print(f"   💾 Repackaging as: {output_file.name}")
            with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zip_out:
                for file_path in tmp_path.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(tmp_path)
                        zip_out.write(file_path, arcname)
            
            print(f"   ✅ Fixed model created: {output_file.name}")
            
            # Try loading the fixed model
            print(f"   📥 Testing fixed model load...")
            
            # Apply compatibility shim
            import sys
            import types
            if 'keras.src.models.functional' not in sys.modules:
                keras_src = types.ModuleType('keras.src')
                sys.modules['keras.src'] = keras_src
                keras_src.models = types.ModuleType('keras.src.models')
                sys.modules['keras.src.models'] = keras_src.models
                keras_src.models.functional = types.ModuleType('keras.src.models.functional')
                keras_src.models.functional.Functional = tf.keras.Model
                sys.modules['keras.src.models.functional'] = keras_src.models.functional
            
            from keras.layers import Normalization
            custom_objects = {'Functional': tf.keras.Model, 'Normalization': Normalization}
            
            try:
                model = tf.keras.models.load_model(
                    str(output_file),
                    compile=False,
                    safe_mode=False,
                    custom_objects=custom_objects
                )
                
                print(f"   ✅ Model loads successfully!")
                print(f"      Input: {model.input_shape}, Output: {model.output_shape}")
                
                # Re-save immediately with TensorFlow 2.13
                final_file = model_dir / f"{model_file.stem}_working.keras"
                print(f"   💾 Re-saving as final: {final_file.name}")
                model.save(str(final_file))
                print(f"   ✅ Final model saved: {final_file.name}")
                print(f"      Size: {final_file.stat().st_size / 1024 / 1024:.2f} MB\n")
                
                success_count += 1
                
            except Exception as e:
                print(f"   ⚠️  Fixed model still has issues: {str(e)[:150]}...")
                print(f"   💡 The model config was fixed, but may need manual intervention\n")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:200]}\n")
        import traceback
        print(f"   {traceback.format_exc()[:300]}...\n")

print(f"{'='*60}")
print(f"📊 Summary: {success_count}/{len(models_to_fix)} models fixed successfully")

if success_count > 0:
    print(f"\n✅ SUCCESS! Use these models:")
    print(f"   - ResNet50_advanced_best_tf215_working.keras")
    print(f"   - EfficientNetB0_advanced_best_tf215_working.keras")
    print(f"\n💡 Update config: DEFAULT_MODEL = \"ResNet50_advanced_best_tf215_working\"")

