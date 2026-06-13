from app.models.appointment import Appointment
from app.models.consultation import Consultation
from app.models.doctor import Doctor
from app.models.medical_test import MedicalTest
from app.models.patient import Patient
from app.models.prescription import Prescription
from app.models.user import User

__all__ = [
    "User",
    "Patient",
    "Doctor",
    "Appointment",
    "Consultation",
    "Prescription",
    "MedicalTest",
]
