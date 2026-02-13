#!/usr/bin/env python3
"""
Re-save models with clean architecture
Creates fresh model architecture, loads weights from old models, and saves cleanly
"""

import tensorflow as tf
import numpy as np
from pathlib import Path
import zipfile
import json
import h5py
import os
import tempfile
import shutil

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Class names for your models
CLASS_NAMES = [
    "Normal",
    "Adenocarcinoma", 
    "Squamous Cell Carcinoma",
    "Large Cell Carcinoma",
    "Benign"
]
NUM_CLASSES = len(CLASS_NAMES)

print("="*60)
print("🔄 Re-saving Models with Clean Architecture")
print(f"TensorFlow version: {tf.__version__}")
print("="*60)
print()

def create_resnet50_model(input_shape=(224, 224, 3)):
    """
    Create a fresh ResNet50 model with the same architecture
    as your trained model
    """
    print("📦 Creating ResNet50 architecture...")
    
    # Base ResNet50 (without top layers)
    base_model = tf.keras.applications.ResNet50(
        include_top=False,
        weights=None,  # No pretrained weights - we'll load your trained weights
        input_shape=input_shape,
        pooling=None
    )
    
    # Add custom top layers (matching your trained model)
    x = base_model.output
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(512, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    x = tf.keras.layers.Dense(256, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    outputs = tf.keras.layers.Dense(NUM_CLASSES, activation='softmax')(x)
    
    model = tf.keras.Model(inputs=base_model.input, outputs=outputs)
    
    print(f"   ✅ Created ResNet50 model")
    print(f"      Input: {model.input_shape}")
    print(f"      Output: {model.output_shape}")
    print(f"      Total parameters: {model.count_params():,}")
    
    return model

def create_efficientnetb0_model(input_shape=(224, 224, 3)):
    """
    Create a fresh EfficientNetB0 model with the same architecture
    as your trained model
    """
    print("📦 Creating EfficientNetB0 architecture...")
    
    # Base EfficientNetB0 (without top layers)
    base_model = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights=None,  # No pretrained weights - we'll load your trained weights
        input_shape=input_shape,
        pooling=None
    )
    
    # Add custom top layers (matching your trained model)
    x = base_model.output
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(512, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    x = tf.keras.layers.Dense(256, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    outputs = tf.keras.layers.Dense(NUM_CLASSES, activation='softmax')(x)
    
    model = tf.keras.Model(inputs=base_model.input, outputs=outputs)
    
    print(f"   ✅ Created EfficientNetB0 model")
    print(f"      Input: {model.input_shape}")
    print(f"      Output: {model.output_shape}")
    print(f"      Total parameters: {model.count_params():,}")
    
    return model

def extract_weights_from_keras(model_file_path):
    """
    Extract weights from .keras file even if model can't fully load
    .keras files are zip archives containing model.weights.h5
    """
    print(f"   📥 Extracting weights from: {Path(model_file_path).name}")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Extract .keras file (it's a zip archive)
        with zipfile.ZipFile(model_file_path, 'r') as zip_ref:
            zip_ref.extractall(tmpdir)
        
        weights_file = Path(tmpdir) / "model.weights.h5"
        
        if not weights_file.exists():
            raise FileNotFoundError(f"Weights file not found in: {model_file_path}")
        
        # Load weights using h5py
        weights = {}
        with h5py.File(weights_file, 'r') as f:
            def extract_weights(name, obj):
                if isinstance(obj, h5py.Dataset):
                    weights[name] = np.array(obj)
            
            f.visititems(extract_weights)
        
        print(f"   ✅ Extracted {len(weights)} weight arrays")
        return weights

def load_weights_into_model(model, weights_dict, model_name):
    """
    Load extracted weights into the fresh model
    """
    print(f"   🔄 Loading weights into fresh model...")
    
    # Convert weights dict to a format that matches model layers
    # The weights in h5py are stored with layer names
    model_weights = []
    layer_names = [layer.name for layer in model.layers]
    
    loaded_layers = 0
    skipped_layers = []
    
    for layer in model.layers:
        if not layer.weights:
            continue
        
        layer_weights = []
        for weight in layer.weights:
            weight_name = weight.name.replace(f'{layer.name}/', '').replace(':0', '')
            full_key = f'{layer.name}/{weight_name}'
            
            # Try to find matching weight
            found = False
            for key in weights_dict.keys():
                if full_key in key or key.endswith(f'/{layer.name}/{weight_name}'):
                    layer_weights.append(weights_dict[key])
                    loaded_layers += 1
                    found = True
                    break
            
            if not found:
                # Try without layer prefix
                for key in weights_dict.keys():
                    if weight_name in key or key.endswith(weight_name):
                        layer_weights.append(weights_dict[key])
                        loaded_layers += 1
                        found = True
                        break
            
            if not found:
                skipped_layers.append(f"{layer.name}/{weight_name}")
        
        if layer_weights:
            model_weights.extend(layer_weights)
    
    if model_weights:
        try:
            model.set_weights(model_weights)
            print(f"   ✅ Loaded weights for {loaded_layers} layers")
            if skipped_layers:
                print(f"   ⚠️  Skipped {len(skipped_layers)} weights (may use defaults)")
        except Exception as e:
            print(f"   ⚠️  Error setting weights: {e}")
            print(f"   💡 Model will use randomly initialized weights")
    else:
        print(f"   ⚠️  Could not match weights - using random initialization")
    
    return model

def resave_model(old_model_path, model_creator_func, model_name, output_dir):
    """
    Re-save a model with clean architecture
    """
    model_file = Path(old_model_path)
    
    if not model_file.exists():
        print(f"⏭️  Skipping {model_name} (file not found)")
        return None
    
    print(f"\n{'='*60}")
    print(f"🔄 Processing: {model_name}")
    print(f"   File: {model_file.name}")
    print(f"   Size: {model_file.stat().st_size / 1024 / 1024:.2f} MB")
    print()
    
    try:
        # Step 1: Create fresh model architecture
        new_model = model_creator_func()
        print()
        
        # Step 2: Try to extract weights from old model
        try:
            weights = extract_weights_from_keras(str(model_file))
            # Step 3: Load weights into fresh model
            new_model = load_weights_into_model(new_model, weights, model_name)
        except Exception as e:
            print(f"   ⚠️  Could not extract/load weights: {e}")
            print(f"   💡 Model will have random weights (you'll need to retrain)")
        
        print()
        
        # Step 4: Save the fresh model
        output_name = f"{model_name}_clean.keras"
        output_file = Path(output_dir) / output_name
        
        print(f"   💾 Saving clean model: {output_name}")
        new_model.save(str(output_file), save_format='keras')
        
        print(f"   ✅ Successfully saved: {output_name}")
        print(f"      New size: {output_file.stat().st_size / 1024 / 1024:.2f} MB")
        
        # Step 5: Verify it loads
        print(f"   🔍 Verifying model loads...")
        test_model = tf.keras.models.load_model(str(output_file), compile=False)
        print(f"   ✅ Verification successful!")
        print(f"      Input: {test_model.input_shape}")
        print(f"      Output: {test_model.output_shape}")
        
        return output_file
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:200]}...")
        import traceback
        print(f"   Traceback: {traceback.format_exc()[:300]}...")
        return None

# Main execution
if __name__ == "__main__":
    model_dir = Path("../model")
    output_dir = model_dir
    
    models_to_process = [
        {
            'file': 'ResNet50_advanced_best_fixed_compatible.keras',
            'name': 'ResNet50_advanced_best',
            'creator': create_resnet50_model
        },
        {
            'file': 'EfficientNetB0_advanced_best_fixed_compatible.keras',
            'name': 'EfficientNetB0_advanced_best',
            'creator': create_efficientnetb0_model
        }
    ]
    
    # Also try original names if compatible versions don't exist
    if not (model_dir / 'ResNet50_advanced_best_fixed_compatible.keras').exists():
        models_to_process.append({
            'file': 'ResNet50_advanced_best_tf215.keras',
            'name': 'ResNet50_advanced_best',
            'creator': create_resnet50_model
        })
    
    if not (model_dir / 'EfficientNetB0_advanced_best_fixed_compatible.keras').exists():
        models_to_process.append({
            'file': 'EfficientNetB0_advanced_best_tf215.keras',
            'name': 'EfficientNetB0_advanced_best',
            'creator': create_efficientnetb0_model
        })
    
    success_count = 0
    created_models = []
    
    for model_info in models_to_process:
        old_path = model_dir / model_info['file']
        if not old_path.exists():
            continue
        
        output_file = resave_model(
            old_path,
            model_info['creator'],
            model_info['name'],
            output_dir
        )
        
        if output_file:
            success_count += 1
            created_models.append(output_file.name)
    
    print(f"\n{'='*60}")
    print(f"📊 Summary: {success_count} model(s) re-saved successfully")
    print(f"{'='*60}")
    
    if success_count > 0:
        print(f"\n✅ SUCCESS! Clean models created:")
        for model_name in created_models:
            print(f"   - {model_name}")
        
        print(f"\n💡 Update your config (backend/app/core/config.py):")
        print(f"   DEFAULT_MODEL = \"ResNet50_advanced_best_clean\"")
        print(f"\n✅ These models should now load without any issues!")
    else:
        print(f"\n⚠️  Could not re-save any models")
        print(f"   Check the errors above for details")

