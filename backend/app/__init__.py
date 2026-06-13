from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_jwt_extended.exceptions import (
    InvalidHeaderError,
    JWTDecodeError,
    NoAuthorizationError,
)
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.extensions import db, jwt
from app.routes.admin_manage import admin_manage_bp
from app.routes.appointments import appointments_bp
from app.routes.auth import auth_bp
from app.routes.consultations import (
    consultations_bp,
    medical_tests_bp,
    prescriptions_bp,
)
from app.routes.dashboards import admin_bp, doctor_bp, patient_bp
from app.routes.doctors import doctors_bp
from app.routes.health import health_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(consultations_bp)
    app.register_blueprint(prescriptions_bp)
    app.register_blueprint(medical_tests_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_manage_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)

    register_error_handlers(app)

    return app


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return jsonify({"message": error.description}), error.code

    @app.errorhandler(JWTDecodeError)
    @app.errorhandler(NoAuthorizationError)
    @app.errorhandler(InvalidHeaderError)
    def handle_jwt_errors(error):
        return jsonify({"message": "Invalid or missing authentication token."}), 401

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if app.debug:
            raise error
        return jsonify({"message": "Something went wrong. Please try again later."}), 500
