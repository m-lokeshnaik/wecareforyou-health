from flask import Blueprint, jsonify, request

from app.models import Appointment, Doctor, Patient, User
from app.utils.decorators import get_current_user, role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")
doctor_bp = Blueprint("doctor", __name__, url_prefix="/api/doctor")
patient_bp = Blueprint("patient", __name__, url_prefix="/api/patient")


@admin_bp.get("/dashboard")
@role_required("admin")
def admin_dashboard():
    user = get_current_user()

    stats = {
        "users": User.query.count(),
        "patients": Patient.query.count(),
        "doctors": Doctor.query.count(),
        "appointments": Appointment.query.count(),
        "pending_appointments": Appointment.query.filter_by(status="pending").count(),
    }

    return jsonify(
        {
            "message": "Admin dashboard data loaded.",
            "user": user.to_dict(),
            "stats": stats,
        }
    )


@doctor_bp.get("/appointments")
@role_required("doctor")
def doctor_appointments():
    user = get_current_user()
    doctor = user.doctor_profile

    if not doctor:
        return jsonify({"message": "Doctor profile not found for this account."}), 404

    status = (request.args.get("status") or "").strip().lower()
    query = Appointment.query.filter_by(doctor_id=doctor.id)

    if status:
        query = query.filter_by(status=status)

    appointments = query.order_by(
        Appointment.appointment_date.asc(),
        Appointment.appointment_time.asc(),
    ).all()

    return jsonify(
        {
            "message": "Doctor appointments loaded.",
            "appointments": [
                item.to_dict(include_relations=True, include_consultation=True)
                for item in appointments
            ],
        }
    )


@doctor_bp.get("/dashboard")
@role_required("doctor")
def doctor_dashboard():
    user = get_current_user()
    doctor = user.doctor_profile

    if not doctor:
        return jsonify({"message": "Doctor profile not found for this account."}), 404

    upcoming = (
        Appointment.query.filter_by(doctor_id=doctor.id)
        .filter(Appointment.status.in_(["pending", "confirmed"]))
        .order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc())
        .all()
    )
    completed = (
        Appointment.query.filter_by(doctor_id=doctor.id, status="completed")
        .order_by(Appointment.appointment_date.desc())
        .limit(10)
        .all()
    )

    return jsonify(
        {
            "message": "Doctor dashboard data loaded.",
            "user": user.to_dict(),
            "upcoming_appointments": [
                item.to_dict(include_relations=True) for item in upcoming
            ],
            "recent_completed_appointments": [
                item.to_dict(include_relations=True) for item in completed
            ],
        }
    )


@patient_bp.get("/dashboard")
@role_required("patient")
def patient_dashboard():
    user = get_current_user()
    patient = user.patient_profile

    if not patient:
        return jsonify({"message": "Patient profile not found for this account."}), 404

    upcoming = (
        Appointment.query.filter_by(patient_id=patient.id)
        .filter(Appointment.status.in_(["pending", "confirmed"]))
        .order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc())
        .all()
    )
    completed = (
        Appointment.query.filter_by(patient_id=patient.id, status="completed")
        .order_by(Appointment.appointment_date.desc())
        .limit(10)
        .all()
    )

    return jsonify(
        {
            "message": "Patient dashboard data loaded.",
            "user": user.to_dict(),
            "upcoming_appointments": [
                item.to_dict(include_relations=True) for item in upcoming
            ],
            "completed_appointments": [
                item.to_dict(include_relations=True) for item in completed
            ],
        }
    )
