from flask import Blueprint, jsonify
from extensions import db
from models.prediction import Prediction
from flask_jwt_extended import jwt_required, get_jwt_identity

history_bp = Blueprint('history', __name__)


@history_bp.route('/', methods=['GET'])
@jwt_required()
def get_user_history():
    try:
        user_id = get_jwt_identity()

        predictions = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.created_at.desc()).all()

        return jsonify({
            'predictions': [pred.to_dict() for pred in predictions]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@history_bp.route('/<int:prediction_id>', methods=['GET'])
@jwt_required()
def get_prediction_detail(prediction_id):
    try:
        user_id = get_jwt_identity()

        prediction = Prediction.query.filter_by(id=prediction_id, user_id=user_id).first()

        if not prediction:
            return jsonify({'error': 'Prediction not found'}), 404

        return jsonify({
            'prediction': prediction.to_dict()
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500