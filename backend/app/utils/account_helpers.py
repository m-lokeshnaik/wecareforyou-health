from app.extensions import db
from app.models import Doctor, Patient, User
from app.utils.helpers import VALID_GENDERS


def create_doctor_account(email, password, full_name, specialty, **kwargs):
    user = User(email=email, role="doctor")
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    doctor = Doctor(
        user_id=user.id,
        full_name=full_name,
        specialty=specialty,
        experience_years=kwargs.get("experience_years", 0),
        qualification=kwargs.get("qualification"),
        designation=kwargs.get("designation"),
        is_available=kwargs.get("is_available", True),
    )
    db.session.add(doctor)
    return user, doctor


def create_patient_account(email, password, full_name, **kwargs):
    gender = kwargs.get("gender")
    if gender and gender not in VALID_GENDERS:
        raise ValueError("Invalid gender value.")

    user = User(email=email, role="patient")
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    patient = Patient(
        user_id=user.id,
        full_name=full_name,
        date_of_birth=kwargs.get("date_of_birth"),
        gender=gender,
        mobile_number=kwargs.get("mobile_number"),
        medical_history=kwargs.get("medical_history"),
    )
    db.session.add(patient)
    return user, patient
