from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import or_

from app.models import Appointment, Doctor
from app.utils.decorators import role_required
from app.utils.helpers import generate_appointment_slots, parse_date

doctors_bp = Blueprint("doctors", __name__, url_prefix="/api/doctors")


@doctors_bp.get("")
@jwt_required()
@role_required("patient", "doctor", "admin")
def list_doctors():
    query = Doctor.query

    search = (request.args.get("q") or "").strip()
    if search:
        query = query.filter(
            or_(
                Doctor.full_name.ilike(f"%{search}%"),
                Doctor.specialty.ilike(f"%{search}%"),
            )
        )

    specialty = (request.args.get("specialty") or "").strip()
    if specialty:
        query = query.filter(Doctor.specialty.ilike(f"%{specialty}%"))

    if request.args.get("available", "").lower() in {"1", "true", "yes"}:
        query = query.filter_by(is_available=True)

    doctors = query.order_by(Doctor.full_name.asc()).all()

    return jsonify(
        {
            "message": "Doctors loaded successfully.",
            "count": len(doctors),
            "doctors": [doctor.to_dict() for doctor in doctors],
        }
    )


@doctors_bp.get("/<int:doctor_id>/availability")
@jwt_required()
@role_required("patient", "doctor", "admin")
def get_doctor_availability(doctor_id):
    doctor = Doctor.query.filter_by(id=doctor_id, is_available=True).first()
    if not doctor:
        return jsonify({"message": "Selected doctor is not available."}), 404

    appointment_date, date_error = parse_date(request.args.get("date"))
    if date_error:
        return jsonify({"message": date_error}), 400
    if not appointment_date:
        return jsonify({"message": "Date is required."}), 400

    booked_times = {
        item.appointment_time
        for item in Appointment.query.filter_by(
            doctor_id=doctor.id,
            appointment_date=appointment_date,
        )
        .filter(Appointment.status.in_(["pending", "confirmed"]))
        .all()
    }
    slots = [
        slot.strftime("%H:%M")
        for slot in generate_appointment_slots()
        if slot not in booked_times
    ]

    return jsonify(
        {
            "message": "Doctor availability loaded.",
            "doctor_id": doctor.id,
            "date": appointment_date.isoformat(),
            "slots": slots,
        }
    )


@doctors_bp.get("/<int:doctor_id>")
@jwt_required()
@role_required("patient", "doctor", "admin")
def get_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({"message": "Doctor not found."}), 404

    return jsonify(
        {
            "message": "Doctor profile loaded.",
            "doctor": doctor.to_dict(),
        }
    )
