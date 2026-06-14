"""Create tables and seed a default admin account."""

from app import create_app
from app.extensions import db
from app.models import User
from app.utils.account_helpers import create_doctor_account, create_patient_account


SAMPLE_DOCTORS = [
    {
        "email": "cardiology@wecareforyou.com",
        "password": "Doctor@123",
        "full_name": "Dr. Ananya Rao",
        "specialty": "Cardiology",
        "experience_years": 12,
        "qualification": "MD Cardiology",
        "designation": "Senior Consultant",
    },
    {
        "email": "orthopedics@wecareforyou.com",
        "password": "Doctor@123",
        "full_name": "Dr. Lokesh Kumar",
        "specialty": "Orthopedics",
        "experience_years": 8,
        "qualification": "MS Orthopedics",
        "designation": "Consultant",
    },
    {
        "email": "general@wecareforyou.com",
        "password": "Doctor@123",
        "full_name": "Dr. Meera Sharma",
        "specialty": "General Medicine",
        "experience_years": 10,
        "qualification": "MBBS, MD",
        "designation": "Physician",
    },
]

SAMPLE_PATIENTS = [
    {
        "email": "patient1@wecareforyou.com",
        "password": "Patient@123",
        "full_name": "Dharan Kumar",
        "gender": "male",
        "mobile_number": "9876543210",
    },
    {
        "email": "patient2@wecareforyou.com",
        "password": "Patient@123",
        "full_name": "Priya Nair",
        "gender": "female",
        "mobile_number": "9876501234",
    },
]


def seed_admin():
    app = create_app()

    with app.app_context():
        db.create_all()

        email = app.config["SEED_ADMIN_EMAIL"]
        password = app.config["SEED_ADMIN_PASSWORD"]

        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"Admin already exists: {email}")
        else:
            admin = User(email=email, role="admin")
            admin.set_password(password)
            db.session.add(admin)
            db.session.commit()
            print(f"Seeded admin account: {email}")

        for doctor in SAMPLE_DOCTORS:
            if not User.query.filter_by(email=doctor["email"]).first():
                create_doctor_account(**doctor)
                print(f"Seeded doctor account: {doctor['email']}")

        for patient in SAMPLE_PATIENTS:
            if not User.query.filter_by(email=patient["email"]).first():
                create_patient_account(**patient)
                print(f"Seeded patient account: {patient['email']}")

        db.session.commit()


if __name__ == "__main__":
    seed_admin()
