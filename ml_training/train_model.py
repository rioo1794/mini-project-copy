"""
Eye Disease Detection - Complete Training Script with Memory Management
Optimized for training all three models sequentially with proper memory cleanup
"""

import os
import gc
import sys
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import EfficientNetB0, ResNet50, VGG16
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import time
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Configure TensorFlow for better memory management
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Reduce warnings
tf.keras.backend.clear_session()  # Clear any previous sessions

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)
os.makedirs('results/plots', exist_ok=True)
os.makedirs('results/reports', exist_ok=True)

# Enable memory growth for GPU (if available)
gpus = tf.config.experimental.list_physical_devices('GPU')
if gpus:
    try:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
        print(f"✅ GPU memory growth enabled for {len(gpus)} GPU(s)")
    except RuntimeError as e:
        print(f"⚠️ GPU configuration warning: {e}")


class MemoryOptimizedEyeDiseaseDetector:
    """
    Memory-optimized trainer for eye disease detection models
    """

    def __init__(self, data_dir, img_size=(224, 224), batch_size=16):
        self.data_dir = data_dir
        self.img_size = img_size
        self.batch_size = batch_size
        self.num_classes = 5
        self.class_names = ['Normal', 'Uveitis', 'Conjunctivitis', 'Cataract', 'Eyelid_Drooping']

        # Storage for results
        self.results = {}
        self.histories = {}

        # Disease information
        self.disease_info = {
            'Normal': {
                'description': 'No abnormalities detected',
                'symptoms': ['Clear vision', 'No redness', 'No swelling', 'No pain'],
                'causes': ['N/A - Healthy eye condition'],
                'specialists': ['General Ophthalmologist'],
                'urgency': 'Low'
            },
            'Uveitis': {
                'description': 'Inflammation of the uvea (middle layer of the eye)',
                'symptoms': ['Eye redness', 'Pain', 'Blurred vision', 'Light sensitivity', 'Floating spots'],
                'causes': [
                    'Autoimmune disorders (e.g., rheumatoid arthritis, lupus)',
                    'Infections (viral, bacterial, fungal, or parasitic)',
                    'Eye injury or trauma',
                    'Inflammatory diseases (e.g., Crohn\'s disease, ulcerative colitis)',
                    'Toxoplasmosis',
                    'Sometimes cause is unknown (idiopathic)'
                ],
                'specialists': ['Uveitis Specialist', 'Retinal Specialist'],
                'urgency': 'High'
            },
            'Conjunctivitis': {
                'description': 'Inflammation of the conjunctiva (pink eye)',
                'symptoms': ['Redness', 'Itching', 'Tearing', 'Discharge', 'Crusting of eyelids'],
                'causes': [
                    'Viral infections (most common - adenovirus)',
                    'Bacterial infections (Staphylococcus, Streptococcus)',
                    'Allergies (pollen, dust mites, pet dander)',
                    'Chemical irritants (chlorine, smoke, air pollution)',
                    'Contact lens wear (improper cleaning)',
                    'Foreign objects in the eye'
                ],
                'specialists': ['General Ophthalmologist', 'Primary Care Physician'],
                'urgency': 'Medium'
            },
            'Cataract': {
                'description': 'Clouding of the eye lens',
                'symptoms': ['Cloudy or blurred vision', 'Difficulty seeing at night', 'Sensitivity to glare',
                             'Fading of colors'],
                'causes': [
                    'Aging (most common cause - age-related cataract)',
                    'Diabetes',
                    'Prolonged exposure to UV radiation',
                    'Smoking and alcohol consumption',
                    'Eye injury or trauma',
                    'Prolonged use of corticosteroid medications',
                    'Genetic factors (congenital cataract)',
                    'Previous eye surgery',
                    'Radiation exposure'
                ],
                'specialists': ['Cataract Surgeon', 'General Ophthalmologist'],
                'urgency': 'Medium'
            },
            'Eyelid_Drooping': {
                'description': 'Ptosis - drooping of upper eyelid',
                'symptoms': ['Drooping eyelids', 'Swelling', 'Irritation', 'Lumps on eyelids',
                             'Difficulty keeping eyes open'],
                'causes': [
                    'Aging (weakening of levator muscle)',
                    'Congenital (present at birth)',
                    'Nerve damage (3rd cranial nerve palsy)',
                    'Muscle disorders (myasthenia gravis)',
                    'Eye injury or trauma',
                    'Neurological conditions (stroke, brain tumor)',
                    'Horner\'s syndrome',
                    'Post-surgical complications',
                    'Diabetes'
                ],
                'specialists': ['Oculoplastic Surgeon', 'Neurologist', 'General Ophthalmologist'],
                'urgency': 'Medium'
            }
        }

    def prepare_data_generators(self, validation_split=0.2):
        """Prepare memory-efficient data generators"""

        print("📊 Preparing data generators...")

        # Training augmentation
        train_datagen = ImageDataGenerator(
            rescale=1. / 255,
            rotation_range=15,
            width_shift_range=0.1,
            height_shift_range=0.1,
            shear_range=0.1,
            zoom_range=0.1,
            horizontal_flip=True,
            brightness_range=[0.8, 1.2],
            validation_split=validation_split
        )

        # Validation (only rescaling)
        val_datagen = ImageDataGenerator(
            rescale=1. / 255,
            validation_split=validation_split
        )

        # Create generators
        self.train_generator = train_datagen.flow_from_directory(
            self.data_dir,
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True,
            seed=42
        )

        self.val_generator = val_datagen.flow_from_directory(
            self.data_dir,
            target_size=self.img_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False,
            seed=42
        )

        print(f"✅ Training samples: {self.train_generator.samples}")
        print(f"✅ Validation samples: {self.val_generator.samples}")
        print(f"✅ Classes: {list(self.train_generator.class_indices.keys())}")

    def build_efficientnet_model(self):
        """Build EfficientNetB0 model"""
        print("🏗️ Building EfficientNetB0...")

        base_model = EfficientNetB0(
            weights='imagenet',
            include_top=False,
            input_shape=(*self.img_size, 3)
        )
        base_model.trainable = False

        model = keras.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            layers.Dense(self.num_classes, activation='softmax')
        ], name='EfficientNetB0')

        return model

    def build_resnet_model(self):
        """Build ResNet50 model"""
        print("🏗️ Building ResNet50...")

        base_model = ResNet50(
            weights='imagenet',
            include_top=False,
            input_shape=(*self.img_size, 3)
        )
        base_model.trainable = False

        model = keras.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.BatchNormalization(),
            layers.Dropout(0.4),
            layers.Dense(1024, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.4),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(self.num_classes, activation='softmax')
        ], name='ResNet50')

        return model

    def build_vgg16_model(self):
        """Build VGG16 model"""
        print("🏗️ Building VGG16...")

        base_model = VGG16(
            weights='imagenet',
            include_top=False,
            input_shape=(*self.img_size, 3)
        )
        base_model.trainable = False

        model = keras.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.4),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(self.num_classes, activation='softmax')
        ], name='VGG16')

        return model

    def compile_model(self, model, learning_rate=1e-3):
        """Compile model"""
        optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
        model.compile(
            optimizer=optimizer,
            loss='categorical_crossentropy',
            metrics=['accuracy']  # Simplified metrics
        )
        return model

    def train_single_model(self, model_name, epochs_stage1=15, epochs_stage2=10):
        """Train a single model - SIMPLIFIED VERSION"""

        print(f"\n{'=' * 60}")
        print(f"🚀 Training {model_name}")
        print(f"{'=' * 60}")

        # Clear memory
        gc.collect()
        tf.keras.backend.clear_session()

        # Build model
        if model_name == 'EfficientNetB0':
            model = self.build_efficientnet_model()
        elif model_name == 'ResNet50':
            model = self.build_resnet_model()
        elif model_name == 'VGG16':
            model = self.build_vgg16_model()
        else:
            raise ValueError(f"Unknown model: {model_name}")

        # Compile
        model = self.compile_model(model)
        print(f"📊 Total parameters: {model.count_params():,}")

        # Callbacks
        callbacks = [
            ModelCheckpoint(
                f'ml_training/models/best_{model_name.lower()}_eye_disease.h5',
                monitor='val_accuracy',
                save_best_only=True,
                mode='max',
                verbose=1
            ),
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]

        # Start timing
        start_time = time.time()

        # TRAIN - Just one stage for simplicity
        print(f"\n🔒 Training {model_name}...")
        history = model.fit(
            self.train_generator,
            epochs=25,  # More epochs since we're only doing one stage
            validation_data=self.val_generator,
            callbacks=callbacks,
            verbose=1
        )

        # Training time
        training_time = time.time() - start_time

        # Get history safely
        combined_history = {
            'accuracy': history.history.get('accuracy', history.history.get('acc', [])),
            'val_accuracy': history.history.get('val_accuracy', history.history.get('val_acc', [])),
            'loss': history.history.get('loss', []),
            'val_loss': history.history.get('val_loss', [])
        }

        # Store
        self.histories[model_name] = combined_history

        # Evaluate
        val_predictions = model.predict(self.val_generator, verbose=0)
        val_predicted_classes = np.argmax(val_predictions, axis=1)
        val_true_classes = self.val_generator.classes

        # Store results
        best_val_acc = max(combined_history['val_accuracy']) if combined_history['val_accuracy'] else 0
        best_val_loss = min(combined_history['val_loss']) if combined_history['val_loss'] else 999

        self.results[model_name] = {
            'final_val_accuracy': best_val_acc,
            'final_val_loss': best_val_loss,
            'training_time_minutes': training_time / 60,
            'total_parameters': model.count_params(),
            'predictions': val_predictions,
            'true_classes': val_true_classes,
            'predicted_classes': val_predicted_classes
        }

        # Save metadata
        metadata = {
            'class_names': self.class_names,
            'disease_info': self.disease_info,
            'img_size': self.img_size,
            'training_date': datetime.now().isoformat(),
            'accuracy': best_val_acc
        }
        joblib.dump(metadata, f'ml_training/models/best_{model_name.lower()}_eye_disease_metadata.pkl')

        print(f"\n✅ {model_name} Training Complete!")
        print(f"📈 Best Validation Accuracy: {best_val_acc:.4f}")
        print(f"📉 Best Validation Loss: {best_val_loss:.4f}")
        print(f"⏰ Training Time: {training_time / 60:.1f} minutes")

        # Clean up
        del model
        gc.collect()
        tf.keras.backend.clear_session()

        return combined_history

    def generate_comparison_report(self):
        """Generate comparison report"""

        print("\n" + "=" * 80)
        print("📊 MODEL COMPARISON REPORT")
        print("=" * 80)

        # Create comparison table
        comparison_data = []
        for model_name, results in self.results.items():
            comparison_data.append({
                'Model': model_name,
                'Accuracy': f"{results['final_val_accuracy']:.4f}",
                'Loss': f"{results['final_val_loss']:.4f}",
                'Parameters': f"{results['total_parameters']:,}",
                'Time (min)': f"{results['training_time_minutes']:.1f}"
            })

        df = pd.DataFrame(comparison_data)
        print("\n" + df.to_string(index=False))

        # Save to CSV
        df.to_csv('model_comparison_results.csv', index=False)
        print(f"\n💾 Results saved to 'model_comparison_results.csv'")

        # Best model
        best_model = max(self.results.keys(),
                         key=lambda x: self.results[x]['final_val_accuracy'])
        print(f"\n🏆 BEST MODEL: {best_model}")
        print(f"   Accuracy: {self.results[best_model]['final_val_accuracy']:.4f}")

    def plot_training_history(self, model_name):
        """Plot training history for a model"""

        if model_name not in self.histories:
            print(f"No history found for {model_name}")
            return

        history = self.histories[model_name]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

        # Accuracy
        ax1.plot(history['accuracy'], label='Training')
        ax1.plot(history['val_accuracy'], label='Validation')
        ax1.set_title(f'{model_name} - Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)

        # Loss
        ax2.plot(history['loss'], label='Training')
        ax2.plot(history['val_loss'], label='Validation')
        ax2.set_title(f'{model_name} - Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)

        plt.tight_layout()
        plt.savefig(f'{model_name.lower()}_training_history.png', dpi=300)
        print(f"📊 Plot saved: {model_name.lower()}_training_history.png")
        plt.close()


def main():
    """
    Main training function with memory optimization
    """

    # Configuration
    DATA_DIR = r"data"

    print("🔬 Eye Disease Detection - Complete Training Pipeline")
    print("=" * 70)
    print("⚙️  Optimized for: Memory efficiency, Sequential training")
    print("=" * 70)

    # Verify data directory
    if not os.path.exists(DATA_DIR):
        print(f"❌ ERROR: Data directory not found: {DATA_DIR}")
        sys.exit(1)

    # Initialize detector
    detector = MemoryOptimizedEyeDiseaseDetector(
        data_dir=DATA_DIR,
        img_size=(224, 224),
        batch_size=16  # Reduced for memory efficiency
    )

    # Prepare data once
    detector.prepare_data_generators(validation_split=0.2)

    # List of models to train
    models_to_train = ['EfficientNetB0', 'ResNet50', 'VGG16']

    print(f"\n📋 Models to train: {', '.join(models_to_train)}")
    print(f"⏰ Estimated total time: 2-3 hours")

    # Train each model sequentially
    for i, model_name in enumerate(models_to_train, 1):
        print(f"\n{'#' * 70}")
        print(f"# Training Model {i}/{len(models_to_train)}: {model_name}")
        print(f"{'#' * 70}")

        try:
            # Train model
            detector.train_single_model(model_name, epochs_stage1=15, epochs_stage2=10)

            # Plot history
            detector.plot_training_history(model_name)

            # Pause between models for memory cleanup
            if i < len(models_to_train):
                print("\n⏸️  Pausing for memory cleanup...")
                time.sleep(5)
                gc.collect()

        except Exception as e:
            print(f"\n❌ Error training {model_name}: {str(e)}")
            print("Continuing to next model...")
            continue

    # Generate final comparison
    if len(detector.results) > 0:
        detector.generate_comparison_report()

    print("\n" + "=" * 70)
    print("🎉 ALL TRAINING COMPLETED!")
    print("=" * 70)
    print(f"✅ Models trained: {len(detector.results)}")
    print(f"📁 Models saved in current directory")
    print(f"📊 Results saved to 'model_comparison_results.csv'")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Training interrupted by user")
        print("Partially trained models have been saved")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        import traceback

        traceback.print_exc()