from flask import Blueprint, request, jsonify
from extensions import db
from models.prediction import Prediction
from models.user import User
from flask_jwt_extended import jwt_required, get_jwt_identity
import os
from datetime import datetime

prediction_bp = Blueprint('prediction', __name__)


@prediction_bp.route('/eye-disease', methods=['POST'])
@jwt_required()
def predict_eye_disease():
    try:
        user_id = get_jwt_identity()

        # Check if image file is provided
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400

        image_file = request.files['image']

        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400

        # Save the uploaded image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"eye_{user_id}_{timestamp}_{image_file.filename}"
        image_path = os.path.join('uploads', filename)
        image_file.save(image_path)

        # TODO: Add your ML model prediction logic here
        # For now, returning mock prediction
        prediction_result = "Cataract"
        confidence = 0.85

        # Save prediction to database
        prediction = Prediction(
            user_id=user_id,
            image_path=image_path,
            prediction_result=prediction_result,
            confidence=confidence
        )

        db.session.add(prediction)
        db.session.commit()

        return jsonify({
            'message': 'Prediction completed',
            'prediction': prediction.to_dict()
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prediction_bp.route('/history', methods=['GET'])
@jwt_required()
def get_prediction_history():
    try:
        user_id = get_jwt_identity()

        predictions = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.created_at.desc()).all()

        return jsonify({
            'predictions': [pred.to_dict() for pred in predictions]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500