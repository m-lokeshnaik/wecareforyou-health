from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Appointment, Doctor
from app.utils.decorators import get_current_user, role_required
from app.utils.helpers import (
    VALID_GENDERS,
    VISIT_NATURES,
    parse_date,
    parse_time,
    validate_appointment_datetime,
    validate_date_of_birth,
)

appointments_bp = Blueprint("appointments", __name__, url_prefix="/api/appointments")


def _get_appointment_or_404(appointment_id):
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return None, (jsonify({"message": "Appointment not found."}), 404)
    return appointment, None


def _serialize_completed_for_patient(appointment):
    data = appointment.to_dict(include_relations=True, include_consultation=True)
    consultation = appointment.consultation
    data["diagnosis"] = consultation.diagnosis if consultation else None
    data["prescriptions"] = (
        [item.to_dict() for item in consultation.prescriptions] if consultation else []
    )
    return data


def _is_slot_booked(doctor_id, appointment_date, appointment_time, exclude_id=None):
    query = Appointment.query.filter_by(
        doctor_id=doctor_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
    ).filter(Appointment.status.in_(["pending", "confirmed"]))
    if exclude_id:
        query = query.filter(Appointment.id != exclude_id)
    return query.first() is not None


def _is_within_patient_change_lock(appointment):
    scheduled_at = datetime.combine(
        appointment.appointment_date,
        appointment.appointment_time,
    )
    return scheduled_at - datetime.now() <= timedelta(hours=1)


@appointments_bp.post("")
@role_required("patient")
def book_appointment():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"message": "Patient profile not found for this account."}), 404

    data = request.get_json(silent=True) or {}
    errors = {}

    doctor_id = data.get("doctor_id")
    if not doctor_id:
        errors["doctor_id"] = "Doctor is required."
    else:
        try:
            doctor_id = int(doctor_id)
        except (TypeError, ValueError):
            errors["doctor_id"] = "Doctor must be a valid ID."

    appointment_date, date_error = parse_date(data.get("appointment_date"))
    if date_error:
        errors["appointment_date"] = date_error
    elif not appointment_date:
        errors["appointment_date"] = "Preferred date is required."

    appointment_time, time_error = parse_time(data.get("appointment_time"))
    if time_error:
        errors["appointment_time"] = time_error
    elif not appointment_time:
        errors["appointment_time"] = "Preferred time is required."

    if appointment_date and appointment_time:
        datetime_error = validate_appointment_datetime(appointment_date, appointment_time)
        if datetime_error:
            errors["appointment_time"] = datetime_error

    visit_nature = (data.get("visit_nature") or "").strip()
    if not visit_nature:
        errors["visit_nature"] = "Nature of visit is required."
    elif visit_nature not in VISIT_NATURES:
        errors["visit_nature"] = "Choose a valid nature of visit."

    dob, dob_error = validate_date_of_birth(data.get("date_of_birth"))
    if dob_error:
        errors["date_of_birth"] = dob_error

    gender = (data.get("gender") or "").strip().lower() or None
    if gender and gender not in VALID_GENDERS:
        errors["gender"] = "Choose a valid gender."

    if errors:
        return jsonify({"message": "Please fix the highlighted fields.", "errors": errors}), 400

    doctor = Doctor.query.filter_by(id=doctor_id, is_available=True).first()
    if not doctor:
        return jsonify({"message": "Selected doctor is not available."}), 404
    if _is_slot_booked(doctor.id, appointment_date, appointment_time):
        return jsonify({"message": "This doctor is already booked at the selected time."}), 409

    optional_fields = {
        "full_name": (data.get("full_name") or "").strip(),
        "date_of_birth": dob,
        "gender": gender,
        "mobile_number": (data.get("mobile_number") or "").strip() or None,
    }

    if optional_fields["full_name"]:
        patient.full_name = optional_fields["full_name"]
    if optional_fields["mobile_number"]:
        patient.mobile_number = optional_fields["mobile_number"]
    if optional_fields["gender"]:
        patient.gender = optional_fields["gender"]
    if optional_fields["date_of_birth"]:
        patient.date_of_birth = optional_fields["date_of_birth"]

    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=doctor.id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        symptoms=(data.get("symptoms") or "").strip() or None,
        visit_nature=visit_nature,
        status="pending",
    )
    db.session.add(appointment)
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Appointment request submitted successfully.",
                "appointment": appointment.to_dict(include_relations=True),
            }
        ),
        201,
    )


@appointments_bp.get("/upcoming")
@role_required("patient")
def upcoming_appointments():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"message": "Patient profile not found for this account."}), 404

    appointments = (
        Appointment.query.filter_by(patient_id=patient.id)
        .filter(Appointment.status.in_(["pending", "confirmed"]))
        .order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc())
        .all()
    )

    return jsonify(
        {
            "message": "Upcoming appointments loaded.",
            "appointments": [
                item.to_dict(include_relations=True) for item in appointments
            ],
        }
    )


@appointments_bp.put("/<int:appointment_id>/reschedule")
@role_required("patient", "admin")
def reschedule_appointment(appointment_id):
    user = get_current_user()
    appointment, error_response = _get_appointment_or_404(appointment_id)
    if error_response:
        return error_response

    if user.role == "patient":
        if not user.patient_profile or appointment.patient_id != user.patient_profile.id:
            return jsonify({"message": "You can only reschedule your own appointments."}), 403
        if _is_within_patient_change_lock(appointment):
            return jsonify(
                {
                    "message": "Appointments cannot be changed within 1 hour of the scheduled time.",
                }
            ), 400

    if appointment.status not in {"pending", "confirmed"}:
        return jsonify({"message": "Only pending or confirmed appointments can be rescheduled."}), 400

    data = request.get_json(silent=True) or {}
    errors = {}

    appointment_date, date_error = parse_date(data.get("appointment_date"))
    if date_error:
        errors["appointment_date"] = date_error
    elif not appointment_date:
        errors["appointment_date"] = "New appointment date is required."

    appointment_time, time_error = parse_time(data.get("appointment_time"))
    if time_error:
        errors["appointment_time"] = time_error
    elif not appointment_time:
        errors["appointment_time"] = "New appointment time is required."

    if appointment_date and appointment_time:
        datetime_error = validate_appointment_datetime(appointment_date, appointment_time)
        if datetime_error:
            errors["appointment_time"] = datetime_error
        elif _is_slot_booked(
            appointment.doctor_id,
            appointment_date,
            appointment_time,
            exclude_id=appointment.id,
        ):
            errors["appointment_time"] = "This doctor is already booked at the selected time."

    if errors:
        return jsonify({"message": "Please fix the highlighted fields.", "errors": errors}), 400

    appointment.appointment_date = appointment_date
    appointment.appointment_time = appointment_time
    if user.role == "patient":
        appointment.status = "pending"

    if data.get("symptoms") is not None:
        appointment.symptoms = (data.get("symptoms") or "").strip() or None
    if data.get("visit_nature") is not None:
        appointment.visit_nature = (data.get("visit_nature") or "").strip() or None

    db.session.commit()

    return jsonify(
        {
            "message": "Appointment rescheduled successfully.",
            "appointment": appointment.to_dict(include_relations=True),
        }
    )


@appointments_bp.put("/<int:appointment_id>/approve")
@role_required("doctor")
def approve_appointment(appointment_id):
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"message": "Doctor profile not found for this account."}), 404

    appointment, error_response = _get_appointment_or_404(appointment_id)
    if error_response:
        return error_response

    if appointment.doctor_id != doctor.id:
        return jsonify({"message": "You can only manage your own appointments."}), 403

    if appointment.status != "pending":
        return jsonify({"message": "Only pending appointments can be approved."}), 400

    appointment.status = "confirmed"
    db.session.commit()

    return jsonify(
        {
            "message": "Appointment approved successfully.",
            "appointment": appointment.to_dict(include_relations=True),
        }
    )


@appointments_bp.put("/<int:appointment_id>/reject")
@role_required("doctor")
def reject_appointment(appointment_id):
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return jsonify({"message": "Doctor profile not found for this account."}), 404

    appointment, error_response = _get_appointment_or_404(appointment_id)
    if error_response:
        return error_response

    if appointment.doctor_id != doctor.id:
        return jsonify({"message": "You can only manage your own appointments."}), 403

    if appointment.status not in {"pending", "confirmed"}:
        return jsonify({"message": "This appointment cannot be rejected."}), 400

    appointment.status = "rejected"
    db.session.commit()

    return jsonify(
        {
            "message": "Appointment rejected successfully.",
            "appointment": appointment.to_dict(include_relations=True),
        }
    )


@appointments_bp.put("/<int:appointment_id>/cancel")
@role_required("patient", "admin")
def cancel_appointment(appointment_id):
    user = get_current_user()
    appointment, error_response = _get_appointment_or_404(appointment_id)
    if error_response:
        return error_response

    if user.role == "patient":
        if not user.patient_profile or appointment.patient_id != user.patient_profile.id:
            return jsonify({"message": "You can only cancel your own appointments."}), 403
        if _is_within_patient_change_lock(appointment):
            return jsonify(
                {
                    "message": "Appointments cannot be changed within 1 hour of the scheduled time.",
                }
            ), 400

    if appointment.status in {"completed", "cancelled", "rejected"}:
        return jsonify({"message": "This appointment cannot be cancelled."}), 400

    appointment.status = "cancelled"
    db.session.commit()

    return jsonify(
        {
            "message": "Appointment cancelled successfully.",
            "appointment": appointment.to_dict(include_relations=True),
        }
    )
