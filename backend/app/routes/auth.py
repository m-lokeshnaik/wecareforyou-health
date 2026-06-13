import re
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, jwt_required

from app.extensions import db
from app.models import Doctor, Patient, User
from app.utils.decorators import get_current_user, role_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _validate_registration_payload(data):
    errors = {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip()
    role = (data.get("role") or "patient").strip().lower()

    if not email:
        errors["email"] = "Email is required."
    elif not EMAIL_PATTERN.match(email):
        errors["email"] = "Enter a valid email address."

    if not password:
        errors["password"] = "Password is required."
    elif len(password) < 8:
        errors["password"] = "Password must be at least 8 characters long."

    if not full_name:
        errors["full_name"] = "Full name is required."

    if role not in {"patient", "doctor"}:
        errors["role"] = "Registration is allowed only for patient or doctor accounts."

    return errors, {
        "email": email,
        "password": password,
        "full_name": full_name,
        "role": role,
        "mobile_number": (data.get("mobile_number") or "").strip() or None,
        "date_of_birth": _parse_date(data.get("date_of_birth")),
        "gender": (data.get("gender") or "").strip().lower() or None,
        "medical_history": (data.get("medical_history") or "").strip() or None,
        "specialty": (data.get("specialty") or "").strip() or None,
        "experience_years": data.get("experience_years"),
        "qualification": (data.get("qualification") or "").strip() or None,
        "designation": (data.get("designation") or "").strip() or None,
    }


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    errors, payload = _validate_registration_payload(data)

    if errors:
        return jsonify({"message": "Please fix the highlighted fields.", "errors": errors}), 400

    if User.query.filter_by(email=payload["email"]).first():
        return jsonify({"message": "An account with this email already exists."}), 409

    user = User(email=payload["email"], role=payload["role"])
    user.set_password(payload["password"])
    db.session.add(user)
    db.session.flush()

    if payload["role"] == "patient":
        if payload["gender"] and payload["gender"] not in {
            "male",
            "female",
            "other",
            "prefer_not_to_say",
        }:
            db.session.rollback()
            return jsonify({"message": "Invalid gender value."}), 400

        db.session.add(
            Patient(
                user_id=user.id,
                full_name=payload["full_name"],
                date_of_birth=payload["date_of_birth"],
                gender=payload["gender"],
                mobile_number=payload["mobile_number"],
                medical_history=payload["medical_history"],
            )
        )
    else:
        if not payload["specialty"]:
            db.session.rollback()
            return jsonify(
                {
                    "message": "Doctor registration requires a specialty.",
                    "errors": {"specialty": "Specialty is required for doctors."},
                }
            ), 400

        experience_years = payload["experience_years"]
        if experience_years is None:
            experience_years = 0
        try:
            experience_years = int(experience_years)
        except (TypeError, ValueError):
            db.session.rollback()
            return jsonify({"message": "Experience must be a whole number."}), 400

        db.session.add(
            Doctor(
                user_id=user.id,
                full_name=payload["full_name"],
                specialty=payload["specialty"],
                experience_years=experience_years,
                qualification=payload["qualification"],
                designation=payload["designation"],
            )
        )

    db.session.commit()

    return (
        jsonify(
            {
                "message": "Registration successful. Please sign in with your new account.",
                "user": user.to_dict(),
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"message": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"message": "Invalid email or password."}), 401

    if not user.is_active:
        return jsonify({"message": "Your account is inactive. Contact the administrator."}), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "email": user.email},
    )

    return jsonify(
        {
            "message": "Login successful.",
            "access_token": access_token,
            "token_type": "Bearer",
            "user": user.to_dict(),
        }
    )


@auth_bp.post("/logout")
@jwt_required()
def logout():
    # Stateless JWT: client removes the token. Endpoint confirms session end for the UI.
    claims = get_jwt()
    return jsonify(
        {
            "message": "Logout successful.",
            "user_id": claims.get("sub"),
            "role": claims.get("role"),
        }
    )


@auth_bp.get("/me")
@jwt_required()
def me():
    user = get_current_user()
    if not user:
        return jsonify({"message": "User account not found."}), 404

    return jsonify({"user": user.to_dict()})


@auth_bp.get("/roles/<role>/check")
@jwt_required()
@role_required("admin", "doctor", "patient")
def role_check(role):
    claims = get_jwt()
    if claims.get("role") != role:
        return jsonify({"message": f"This endpoint is restricted to {role} users."}), 403

    return jsonify({"message": f"Access granted for {role}.", "role": role})
