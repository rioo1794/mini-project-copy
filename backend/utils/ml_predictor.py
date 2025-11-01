import tensorflow as tf
import numpy as np
from PIL import Image
import joblib
import os


class EyeDiseasePredictor:
    def __init__(self):
        model_path = 'ml_models/best_efficientnetb0_eye_disease.h5'
        metadata_path = 'ml_models/best_efficientnetb0_eye_disease_metadata.pkl'

        self.model = tf.keras.models.load_model(model_path)
        metadata = joblib.load(metadata_path)

        self.class_names = metadata['class_names']
        self.disease_info = metadata['disease_info']
        self.img_size = metadata.get('img_size', (224, 224))

        print("✅ ML Model loaded successfully")

    def predict(self, image_path):
        # Load and preprocess
        img = Image.open(image_path).convert('RGB')
        img = img.resize(self.img_size)
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Predict
        predictions = self.model.predict(img_array, verbose=0)[0]

        # Get top prediction
        top_idx = np.argmax(predictions)
        disease = self.class_names[top_idx]
        confidence = float(predictions[top_idx]) * 100

        info = self.disease_info.get(disease, {})

        return {
            'success': True,
            'prediction': {
                'disease': disease,
                'confidence': round(confidence, 2),
                'description': info.get('description', ''),
                'symptoms': info.get('symptoms', []),
                'causes': info.get('causes', []),  # NEW
                'specialists': info.get('specialists', []),
                'urgency': info.get('urgency', 'Medium')
            },
            'all_predictions': [
                {
                    'disease': self.class_names[i],
                    'confidence': round(float(predictions[i]) * 100, 2)
                } for i in range(len(self.class_names))
            ]
        }


# Singleton instance
_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = EyeDiseasePredictor()
    return _predictor