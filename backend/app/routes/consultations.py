from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Appointment, Consultation, MedicalTest, Prescription
from app.utils.decorators import get_current_user, role_required

consultations_bp = Blueprint("consultations", __name__, url_prefix="/api/consultations")
prescriptions_bp = Blueprint("prescriptions", __name__, url_prefix="/api/prescriptions")
medical_tests_bp = Blueprint("medical_tests", __name__, url_prefix="/api/medical-tests")


def _get_doctor_appointment(appointment_id):
    user = get_current_user()
    doctor = user.doctor_profile
    if not doctor:
        return None, None, (jsonify({"message": "Doctor profile not found for this account."}), 404)

    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return None, None, (jsonify({"message": "Appointment not found."}), 404)

    if appointment.doctor_id != doctor.id:
        return None, None, (jsonify({"message": "You can only manage your own appointments."}), 403)

    return doctor, appointment, None


def _build_prescription(consultation_id, item):
    timing = (item.get("timing") or "AF").strip().upper()
    if timing not in {"AF", "BF"}:
        timing = "AF"

    duration_days = item.get("duration_days")
    if duration_days is not None:
        try:
            duration_days = int(duration_days)
        except (TypeError, ValueError):
            duration_days = None

    return Prescription(
        consultation_id=consultation_id,
        medicine_name=(item.get("medicine_name") or "").strip(),
        dosage=(item.get("dosage") or "0-0-1").strip(),
        timing=timing,
        duration_days=duration_days,
        notes=(item.get("notes") or "").strip() or None,
    )


def _build_medical_test(consultation_id, item):
    status = (item.get("status") or "recommended").strip().lower()
    if status not in {"recommended", "scheduled", "completed", "cancelled"}:
        status = "recommended"

    return MedicalTest(
        consultation_id=consultation_id,
        test_name=(item.get("test_name") or "").strip(),
        status=status,
        notes=(item.get("notes") or "").strip() or None,
        result=(item.get("result") or "").strip() or None,
    )


@consultations_bp.get("/completed")
@role_required("patient")
def completed_consultations():
    user = get_current_user()
    patient = user.patient_profile
    if not patient:
        return jsonify({"message": "Patient profile not found for this account."}), 404

    appointments = (
        Appointment.query.filter_by(patient_id=patient.id, status="completed")
        .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc())
        .all()
    )

    results = []
    for appointment in appointments:
        entry = appointment.to_dict(include_relations=True, include_consultation=True)
        consultation = appointment.consultation
        entry["appointment_date"] = appointment.appointment_date.isoformat()
        entry["doctor_name"] = appointment.doctor.full_name if appointment.doctor else None
        entry["diagnosis"] = consultation.diagnosis if consultation else None
        entry["prescriptions"] = (
            [item.to_dict() for item in consultation.prescriptions] if consultation else []
        )
        entry["medical_tests"] = (
            [item.to_dict() for item in consultation.medical_tests] if consultation else []
        )
        results.append(entry)

    return jsonify(
        {
            "message": "Completed consultations loaded.",
            "consultations": results,
        }
    )


@consultations_bp.post("")
@role_required("doctor")
def create_consultation():
    data = request.get_json(silent=True) or {}
    appointment_id = data.get("appointment_id")

    if not appointment_id:
        return jsonify({"message": "appointment_id is required."}), 400

    try:
        appointment_id = int(appointment_id)
    except (TypeError, ValueError):
        return jsonify({"message": "appointment_id must be a valid number."}), 400

    _, appointment, error_response = _get_doctor_appointment(appointment_id)
    if error_response:
        return error_response

    if appointment.status not in {"confirmed", "pending"}:
        return jsonify({"message": "Consultation can only be recorded for active appointments."}), 400

    if appointment.consultation:
        return jsonify({"message": "Consultation already exists for this appointment."}), 409

    consultation = Consultation(
        appointment_id=appointment.id,
        current_symptoms=(data.get("current_symptoms") or data.get("symptoms") or "").strip() or None,
        physical_examination=(data.get("physical_examination") or "").strip() or None,
        treatment_plan=(data.get("treatment_plan") or "").strip() or None,
        diagnosis=(data.get("diagnosis") or "").strip() or None,
    )
    db.session.add(consultation)
    db.session.flush()

    prescriptions_data = data.get("prescriptions") or []
    if not isinstance(prescriptions_data, list):
        db.session.rollback()
        return jsonify({"message": "prescriptions must be a list."}), 400

    for item in prescriptions_data:
        medicine_name = (item.get("medicine_name") or "").strip()
        if not medicine_name:
            continue
        db.session.add(_build_prescription(consultation.id, item))

    tests_data = data.get("medical_tests") or []
    if not isinstance(tests_data, list):
        db.session.rollback()
        return jsonify({"message": "medical_tests must be a list."}), 400

    for item in tests_data:
        test_name = (item.get("test_name") or "").strip()
        if not test_name:
            continue
        db.session.add(_build_medical_test(consultation.id, item))

    appointment.status = "completed"
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Consultation recorded successfully.",
                "consultation": consultation.to_dict(include_details=True),
                "appointment": appointment.to_dict(include_relations=True),
            }
        ),
        201,
    )


@prescriptions_bp.post("")
@role_required("doctor")
def add_prescription():
    data = request.get_json(silent=True) or {}
    consultation_id = data.get("consultation_id")

    if not consultation_id:
        return jsonify({"message": "consultation_id is required."}), 400

    consultation = Consultation.query.get(consultation_id)
    if not consultation:
        return jsonify({"message": "Consultation not found."}), 404

    _, _, error_response = _get_doctor_appointment(consultation.appointment_id)
    if error_response:
        return error_response

    medicine_name = (data.get("medicine_name") or "").strip()
    if not medicine_name:
        return jsonify({"message": "medicine_name is required."}), 400

    prescription = _build_prescription(consultation.id, data)
    prescription.medicine_name = medicine_name
    db.session.add(prescription)
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Prescription added successfully.",
                "prescription": prescription.to_dict(),
            }
        ),
        201,
    )


@medical_tests_bp.post("")
@role_required("doctor")
def add_medical_test():
    data = request.get_json(silent=True) or {}
    consultation_id = data.get("consultation_id")

    if not consultation_id:
        return jsonify({"message": "consultation_id is required."}), 400

    consultation = Consultation.query.get(consultation_id)
    if not consultation:
        return jsonify({"message": "Consultation not found."}), 404

    _, _, error_response = _get_doctor_appointment(consultation.appointment_id)
    if error_response:
        return error_response

    test_name = (data.get("test_name") or "").strip()
    if not test_name:
        return jsonify({"message": "test_name is required."}), 400

    medical_test = _build_medical_test(consultation.id, data)
    medical_test.test_name = test_name
    db.session.add(medical_test)
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Medical test recommended successfully.",
                "medical_test": medical_test.to_dict(),
            }
        ),
        201,
    )
