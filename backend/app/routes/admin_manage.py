from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Appointment, Doctor, Patient, User
from app.utils.account_helpers import create_doctor_account, create_patient_account
from app.utils.decorators import role_required
from app.utils.helpers import (
    VALID_GENDERS,
    normalize_email,
    parse_date,
    parse_time,
    validate_email,
    validate_password,
)

admin_manage_bp = Blueprint("admin_manage", __name__, url_prefix="/api/admin")


@admin_manage_bp.get("/doctors")
@role_required("admin")
def list_doctors():
    doctors = Doctor.query.order_by(Doctor.full_name.asc()).all()
    return jsonify(
        {
            "message": "Doctors loaded successfully.",
            "doctors": [
                {**doctor.to_dict(), "email": doctor.user.email if doctor.user else None}
                for doctor in doctors
            ],
        }
    )


@admin_manage_bp.get("/patients")
@role_required("admin")
def list_patients():
    patients = Patient.query.order_by(Patient.full_name.asc()).all()
    return jsonify(
        {
            "message": "Patients loaded successfully.",
            "patients": [
                {**patient.to_dict(), "email": patient.user.email if patient.user else None}
                for patient in patients
            ],
        }
    )


def _doctor_payload(data, require_password=False):
    errors = {}
    email = normalize_email(data.get("email"))
    password = data.get("password") or ""
    full_name = (data.get("full_name") or data.get("name") or "").strip()
    specialty = (data.get("specialty") or "").strip()

    email_error = validate_email(email)
    if email_error:
        errors["email"] = email_error

    if require_password:
        password_error = validate_password(password)
        if password_error:
            errors["password"] = password_error

    if not full_name:
        errors["full_name"] = "Doctor name is required."
    if not specialty:
        errors["specialty"] = "Specialty is required."

    experience_years = data.get("experience_years", data.get("experience", 0))
    try:
        experience_years = int(experience_years)
    except (TypeError, ValueError):
        errors["experience_years"] = "Experience must be a whole number."

    return errors, {
        "email": email,
        "password": password,
        "full_name": full_name,
        "specialty": specialty,
        "experience_years": experience_years if "experience_years" not in errors else 0,
        "qualification": (data.get("qualification") or "").strip() or None,
        "designation": (data.get("designation") or "").strip() or None,
        "is_available": data.get("is_available", True),
    }


def _patient_payload(data, require_password=False):
    errors = {}
    email = normalize_email(data.get("email"))
    password = data.get("password") or ""
    full_name = (data.get("full_name") or data.get("name") or "").strip()

    email_error = validate_email(email)
    if email_error:
        errors["email"] = email_error

    if require_password:
        password_error = validate_password(password)
        if password_error:
            errors["password"] = password_error

    if not full_name:
        errors["full_name"] = "Patient name is required."

    gender = (data.get("gender") or "").strip().lower() or None
    if gender and gender not in VALID_GENDERS:
        errors["gender"] = "Invalid gender value."

    date_of_birth, dob_error = parse_date(data.get("date_of_birth") or data.get("dob"))
    if dob_error:
        errors["date_of_birth"] = dob_error

    return errors, {
        "email": email,
        "password": password,
        "full_name": full_name,
        "date_of_birth": date_of_birth,
        "gender": gender,
        "mobile_number": (data.get("mobile_number") or data.get("mobile") or "").strip() or None,
        "medical_history": (data.get("medical_history") or "").strip() or None,
    }


@admin_manage_bp.post("/doctors")
@role_required("admin")
def add_doctor():
    data = request.get_json(silent=True) or {}
    errors, payload = _doctor_payload(data, require_password=True)

    if errors:
        return jsonify({"message": "Please fix the highlighted fields.", "errors": errors}), 400

    if User.query.filter_by(email=payload["email"]).first():
        return jsonify({"message": "An account with this email already exists."}), 409

    user, doctor = create_doctor_account(
        email=payload["email"],
        password=payload["password"],
        full_name=payload["full_name"],
        specialty=payload["specialty"],
        experience_years=payload["experience_years"],
        qualification=payload["qualification"],
        designation=payload["designation"],
        is_available=bool(payload["is_available"]),
    )
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Doctor added successfully.",
                "doctor": doctor.to_dict(),
                "user": user.to_dict(),
            }
        ),
        201,
    )


@admin_manage_bp.put("/doctors/<int:doctor_id>")
@role_required("admin")
def update_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({"message": "Doctor not found."}), 404

    data = request.get_json(silent=True) or {}

    if "full_name" in data or "name" in data:
        doctor.full_name = (data.get("full_name") or data.get("name") or "").strip()
    if "specialty" in data:
        doctor.specialty = (data.get("specialty") or "").strip()
    if "experience_years" in data or "experience" in data:
        try:
            doctor.experience_years = int(
                data.get("experience_years", data.get("experience"))
            )
        except (TypeError, ValueError):
            return jsonify({"message": "Experience must be a whole number."}), 400
    if "qualification" in data:
        doctor.qualification = (data.get("qualification") or "").strip() or None
    if "designation" in data:
        doctor.designation = (data.get("designation") or "").strip() or None
    if "is_available" in data:
        doctor.is_available = bool(data.get("is_available"))

    if "email" in data:
        email = normalize_email(data.get("email"))
        email_error = validate_email(email)
        if email_error:
            return jsonify({"message": email_error}), 400
        existing = User.query.filter(User.email == email, User.id != doctor.user_id).first()
        if existing:
            return jsonify({"message": "Another account already uses this email."}), 409
        doctor.user.email = email

    if data.get("password"):
        password_error = validate_password(data.get("password"))
        if password_error:
            return jsonify({"message": password_error}), 400
        doctor.user.set_password(data.get("password"))

    db.session.commit()

    return jsonify(
        {
            "message": "Doctor updated successfully.",
            "doctor": doctor.to_dict(),
        }
    )


@admin_manage_bp.delete("/doctors/<int:doctor_id>")
@role_required("admin")
def delete_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({"message": "Doctor not found."}), 404

    user = doctor.user
    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "Doctor deleted successfully."})


@admin_manage_bp.post("/patients")
@role_required("admin")
def add_patient():
    data = request.get_json(silent=True) or {}
    errors, payload = _patient_payload(data, require_password=True)

    if errors:
        return jsonify({"message": "Please fix the highlighted fields.", "errors": errors}), 400

    if User.query.filter_by(email=payload["email"]).first():
        return jsonify({"message": "An account with this email already exists."}), 409

    try:
        user, patient = create_patient_account(
            email=payload["email"],
            password=payload["password"],
            full_name=payload["full_name"],
            date_of_birth=payload["date_of_birth"],
            gender=payload["gender"],
            mobile_number=payload["mobile_number"],
            medical_history=payload["medical_history"],
        )
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    db.session.commit()

    return (
        jsonify(
            {
                "message": "Patient added successfully.",
                "patient": patient.to_dict(),
                "user": user.to_dict(),
            }
        ),
        201,
    )


@admin_manage_bp.put("/patients/<int:patient_id>")
@role_required("admin")
def update_patient(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({"message": "Patient not found."}), 404

    data = request.get_json(silent=True) or {}

    if "full_name" in data or "name" in data:
        patient.full_name = (data.get("full_name") or data.get("name") or "").strip()
    if "mobile_number" in data or "mobile" in data:
        patient.mobile_number = (
            (data.get("mobile_number") or data.get("mobile") or "").strip() or None
        )
    if "medical_history" in data:
        patient.medical_history = (data.get("medical_history") or "").strip() or None
    if "gender" in data:
        gender = (data.get("gender") or "").strip().lower() or None
        if gender and gender not in VALID_GENDERS:
            return jsonify({"message": "Invalid gender value."}), 400
        patient.gender = gender
    if "date_of_birth" in data or "dob" in data:
        dob, dob_error = parse_date(data.get("date_of_birth") or data.get("dob"))
        if dob_error:
            return jsonify({"message": dob_error}), 400
        patient.date_of_birth = dob

    if "email" in data:
        email = normalize_email(data.get("email"))
        email_error = validate_email(email)
        if email_error:
            return jsonify({"message": email_error}), 400
        existing = User.query.filter(User.email == email, User.id != patient.user_id).first()
        if existing:
            return jsonify({"message": "Another account already uses this email."}), 409
        patient.user.email = email

    if data.get("password"):
        password_error = validate_password(data.get("password"))
        if password_error:
            return jsonify({"message": password_error}), 400
        patient.user.set_password(data.get("password"))

    db.session.commit()

    return jsonify(
        {
            "message": "Patient updated successfully.",
            "patient": patient.to_dict(),
        }
    )


@admin_manage_bp.delete("/patients/<int:patient_id>")
@role_required("admin")
def delete_patient(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({"message": "Patient not found."}), 404

    user = patient.user
    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "Patient deleted successfully."})


@admin_manage_bp.get("/appointments")
@role_required("admin")
def list_appointments():
    status = (request.args.get("status") or "").strip().lower()
    query = Appointment.query

    if status:
        query = query.filter_by(status=status)

    appointments = query.order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc(),
    ).all()

    return jsonify(
        {
            "message": "Appointments loaded successfully.",
            "count": len(appointments),
            "appointments": [
                item.to_dict(include_relations=True, include_consultation=True)
                for item in appointments
            ],
        }
    )


@admin_manage_bp.put("/appointments/<int:appointment_id>")
@role_required("admin")
def manage_appointment(appointment_id):
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({"message": "Appointment not found."}), 404

    data = request.get_json(silent=True) or {}

    if "appointment_date" in data:
        appointment_date, date_error = parse_date(data.get("appointment_date"))
        if date_error:
            return jsonify({"message": date_error}), 400
        if appointment_date:
            appointment.appointment_date = appointment_date

    if "appointment_time" in data:
        appointment_time, time_error = parse_time(data.get("appointment_time"))
        if time_error:
            return jsonify({"message": time_error}), 400
        if appointment_time:
            appointment.appointment_time = appointment_time

    if "status" in data:
        status = (data.get("status") or "").strip().lower()
        if status not in {
            "pending",
            "confirmed",
            "completed",
            "cancelled",
            "rejected",
        }:
            return jsonify({"message": "Invalid appointment status."}), 400
        appointment.status = status

    if "symptoms" in data:
        appointment.symptoms = (data.get("symptoms") or "").strip() or None
    if "visit_nature" in data:
        appointment.visit_nature = (data.get("visit_nature") or "").strip() or None
    if "doctor_id" in data:
        try:
            doctor_id = int(data.get("doctor_id"))
        except (TypeError, ValueError):
            return jsonify({"message": "doctor_id must be a valid number."}), 400
        if not Doctor.query.get(doctor_id):
            return jsonify({"message": "Doctor not found."}), 404
        appointment.doctor_id = doctor_id

    db.session.commit()

    return jsonify(
        {
            "message": "Appointment updated successfully.",
            "appointment": appointment.to_dict(include_relations=True),
        }
    )
