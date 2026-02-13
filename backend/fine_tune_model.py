"""
Fine-tuning script for LungScan AI models
Fine-tunes pre-trained models on your CT scan dataset to improve accuracy
"""

import tensorflow as tf
import numpy as np
from PIL import Image
import os
from pathlib import Path
import json
from typing import Tuple, List, Dict
import logging
from datetime import datetime

# Suppress TensorFlow INFO and WARNING messages
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
tf.get_logger().setLevel('ERROR')

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Class names matching your model
CLASS_NAMES = [
    "Normal",
    "Adenocarcinoma",
    "Squamous Cell Carcinoma",
    "Large Cell Carcinoma",
    "Benign"
]

class ModelFineTuner:
    """Fine-tune pre-trained models on CT scan data"""
    
    def __init__(self, model_path: str, output_dir: str = "fine_tuned_models"):
        self.model_path = Path(model_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def load_model(self, model_name: str) -> tf.keras.Model:
        """Load a pre-trained model"""
        model_file = self.model_path / f"{model_name}.keras"
        if not model_file.exists():
            model_file = self.model_path / f"{model_name}.h5"
        
        if not model_file.exists():
            raise FileNotFoundError(f"Model not found: {model_file}")
        
        logger.info(f"Loading model: {model_name}")
        try:
            model = tf.keras.models.load_model(str(model_file), compile=False)
            logger.info(f"✅ Loaded model: {model_name}")
            logger.info(f"   Input shape: {model.input_shape}")
            logger.info(f"   Output shape: {model.output_shape}")
            return model
        except Exception as e:
            logger.error(f"❌ Error loading model: {e}")
            raise
    
    def prepare_dataset(
        self,
        data_dir: str,
        image_size: Tuple[int, int] = (224, 224),
        batch_size: int = 32,
        validation_split: float = 0.2,
        use_imagenet_norm: bool = True
    ) -> Tuple[tf.data.Dataset, tf.data.Dataset]:
        """
        Prepare training and validation datasets
        
        Expected directory structure:
        data_dir/
          Normal/
            image1.jpg
            image2.jpg
          Adenocarcinoma/
            image1.jpg
          Squamous Cell Carcinoma/
            image1.jpg
          Large Cell Carcinoma/
            image1.jpg
          Benign/
            image1.jpg
        """
        data_path = Path(data_dir)
        if not data_path.exists():
            raise FileNotFoundError(f"Data directory not found: {data_dir}")
        
        logger.info(f"Preparing dataset from: {data_dir}")
        
        # Collect all images with labels
        image_paths = []
        labels = []
        
        for class_idx, class_name in enumerate(CLASS_NAMES):
            class_dir = data_path / class_name
            if not class_dir.exists():
                logger.warning(f"Class directory not found: {class_dir}")
                continue
            
            class_images = list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.jpeg")) + \
                          list(class_dir.glob("*.png")) + list(class_dir.glob("*.dcm"))
            
            for img_path in class_images:
                image_paths.append(str(img_path))
                labels.append(class_idx)
            
            logger.info(f"  {class_name}: {len(class_images)} images")
        
        if not image_paths:
            raise ValueError("No images found in data directory!")
        
        logger.info(f"Total images: {len(image_paths)}")
        
        # Create dataset
        def preprocess_image(image_path: str, label: int):
            """Preprocess single image"""
            img = tf.io.read_file(image_path)
            img = tf.image.decode_image(img, channels=3)
            img = tf.image.resize(img, image_size)
            img = tf.cast(img, tf.float32) / 255.0
            
            if use_imagenet_norm:
                # ImageNet normalization
                mean = tf.constant([0.485, 0.456, 0.406])
                std = tf.constant([0.229, 0.224, 0.225])
                img = (img - mean) / std
            
            return img, label
        
        # Create TensorFlow dataset with proper preprocessing
        def load_and_preprocess(path: str, label: int):
            """Load and preprocess image"""
            img = tf.io.read_file(path)
            img = tf.image.decode_image(img, channels=3, expand_animations=False)
            img = tf.image.resize(img, image_size)
            img = tf.cast(img, tf.float32) / 255.0
            
            if use_imagenet_norm:
                # ImageNet normalization
                mean = tf.constant([0.485, 0.456, 0.406], dtype=tf.float32)
                std = tf.constant([0.229, 0.224, 0.225], dtype=tf.float32)
                img = (img - mean) / std
            
            return img, tf.one_hot(label, len(CLASS_NAMES))
        
        # Create TensorFlow dataset
        dataset = tf.data.Dataset.from_tensor_slices((image_paths, labels))
        dataset = dataset.map(load_and_preprocess, num_parallel_calls=tf.data.AUTOTUNE)
        
        # Shuffle and split
        dataset = dataset.shuffle(buffer_size=len(image_paths))
        
        # Split into train and validation
        total_size = len(image_paths)
        val_size = int(total_size * validation_split)
        train_size = total_size - val_size
        
        train_dataset = dataset.take(train_size)
        val_dataset = dataset.skip(train_size)
        
        # Batch and prefetch
        train_dataset = train_dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
        val_dataset = val_dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
        
        logger.info(f"Train samples: {train_size}, Validation samples: {val_size}")
        
        return train_dataset, val_dataset
    
    def fine_tune_model(
        self,
        model: tf.keras.Model,
        train_dataset: tf.data.Dataset,
        val_dataset: tf.data.Dataset,
        model_name: str,
        epochs: int = 10,
        learning_rate: float = 1e-4,
        freeze_base: bool = True,
        fine_tune_layers: int = 10
    ) -> tf.keras.Model:
        """
        Fine-tune a pre-trained model
        
        Args:
            model: Pre-trained model
            train_dataset: Training dataset
            val_dataset: Validation dataset
            model_name: Name for saving the fine-tuned model
            epochs: Number of training epochs
            learning_rate: Learning rate for fine-tuning
            freeze_base: If True, freeze base layers and only train top layers
            fine_tune_layers: Number of top layers to fine-tune (if freeze_base=False)
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Fine-tuning model: {model_name}")
        logger.info(f"{'='*60}\n")
        
        # Create a copy of the model for fine-tuning
        fine_tuned_model = tf.keras.models.clone_model(model)
        fine_tuned_model.set_weights(model.get_weights())
        
        # Freeze base layers if requested
        if freeze_base:
            # Freeze all layers except the last few
            for layer in fine_tuned_model.layers[:-fine_tune_layers]:
                layer.trainable = False
            logger.info(f"Frozen {len(fine_tuned_model.layers) - fine_tune_layers} base layers")
            logger.info(f"Training {fine_tune_layers} top layers")
        else:
            # Make all layers trainable
            for layer in fine_tuned_model.layers:
                layer.trainable = True
            logger.info("All layers are trainable")
        
        # Compile model
        fine_tuned_model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_k_categorical_accuracy']
        )
        
        # Callbacks
        callbacks = [
            tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=5,
                restore_best_weights=True,
                verbose=1
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                min_lr=1e-7,
                verbose=1
            ),
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(self.output_dir / f"{model_name}_best.keras"),
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            )
        ]
        
        # Train
        logger.info("Starting training...")
        history = fine_tuned_model.fit(
            train_dataset,
            validation_data=val_dataset,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        # Save final model
        final_model_path = self.output_dir / f"{model_name}_fine_tuned.keras"
        fine_tuned_model.save(str(final_model_path))
        logger.info(f"✅ Saved fine-tuned model: {final_model_path}")
        
        # Save training history
        history_path = self.output_dir / f"{model_name}_history.json"
        history_dict = {
            'loss': [float(x) for x in history.history['loss']],
            'accuracy': [float(x) for x in history.history['accuracy']],
            'val_loss': [float(x) for x in history.history['val_loss']],
            'val_accuracy': [float(x) for x in history.history['val_accuracy']]
        }
        with open(history_path, 'w') as f:
            json.dump(history_dict, f, indent=2)
        logger.info(f"✅ Saved training history: {history_path}")
        
        return fine_tuned_model
    
    def evaluate_model(
        self,
        model: tf.keras.Model,
        val_dataset: tf.data.Dataset
    ) -> Dict[str, float]:
        """Evaluate model on validation set"""
        logger.info("Evaluating model...")
        results = model.evaluate(val_dataset, verbose=1)
        
        metrics = {
            'loss': results[0],
            'accuracy': results[1],
            'top_k_accuracy': results[2] if len(results) > 2 else 0.0
        }
        
        logger.info(f"Validation Loss: {metrics['loss']:.4f}")
        logger.info(f"Validation Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Top-K Accuracy: {metrics['top_k_accuracy']:.4f}")
        
        return metrics


def main():
    """Main fine-tuning function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Fine-tune LungScan AI models')
    parser.add_argument('--model', type=str, required=True,
                       help='Model name to fine-tune (e.g., ResNet50_advanced_best_tf215)')
    parser.add_argument('--data', type=str, required=True,
                       help='Path to training data directory')
    parser.add_argument('--model-path', type=str, default='../model',
                       help='Path to model directory')
    parser.add_argument('--output', type=str, default='fine_tuned_models',
                       help='Output directory for fine-tuned models')
    parser.add_argument('--epochs', type=int, default=10,
                       help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32,
                       help='Batch size for training')
    parser.add_argument('--learning-rate', type=float, default=1e-4,
                       help='Learning rate for fine-tuning')
    parser.add_argument('--freeze-base', action='store_true',
                       help='Freeze base layers, only train top layers')
    parser.add_argument('--fine-tune-layers', type=int, default=10,
                       help='Number of top layers to fine-tune')
    parser.add_argument('--validation-split', type=float, default=0.2,
                       help='Validation split ratio')
    
    args = parser.parse_args()
    
    # Initialize fine-tuner
    tuner = ModelFineTuner(args.model_path, args.output)
    
    # Load model
    model = tuner.load_model(args.model)
    
    # Prepare dataset
    train_dataset, val_dataset = tuner.prepare_dataset(
        args.data,
        batch_size=args.batch_size,
        validation_split=args.validation_split
    )
    
    # Fine-tune
    fine_tuned_model = tuner.fine_tune_model(
        model,
        train_dataset,
        val_dataset,
        args.model,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        freeze_base=args.freeze_base,
        fine_tune_layers=args.fine_tune_layers
    )
    
    # Evaluate
    metrics = tuner.evaluate_model(fine_tuned_model, val_dataset)
    
    logger.info("\n" + "="*60)
    logger.info("✅ Fine-tuning complete!")
    logger.info(f"Model saved to: {tuner.output_dir / f'{args.model}_fine_tuned.keras'}")
    logger.info("="*60)


if __name__ == "__main__":
    main()

