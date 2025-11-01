from flask import Flask, jsonify
from flask_cors import CORS
import os
from datetime import timedelta
from extensions import db, jwt, bcrypt

def create_app():
    # Initialize Flask
    app = Flask(__name__)

    # Configuration - Use simpler database path in current directory
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///eye_disease.db'  # Simple path in current directory
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['REPORTS_FOLDER'] = 'reports'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

    # Create folders
    for folder in ['uploads', 'reports']:
        os.makedirs(folder, exist_ok=True)

    # Initialize extensions with app
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    from routes.auth import auth_bp
    from routes.prediction import prediction_bp
    from routes.history import history_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(prediction_bp, url_prefix='/api/predict')
    app.register_blueprint(history_bp, url_prefix='/api/history')

    # Health check
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({
            'status': 'healthy',
            'message': 'Eye Disease Detection API is running'
        })

    # Create tables
    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created successfully")
        except Exception as e:
            print(f"❌ Error creating database: {e}")

    return app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    print("🚀 Starting Flask backend on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)