from app.extensions import db
from app.models.user import TimestampMixin


class Consultation(db.Model, TimestampMixin):
    __tablename__ = "consultations"

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(
        db.Integer,
        db.ForeignKey("appointments.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    current_symptoms = db.Column(db.Text, nullable=True)
    physical_examination = db.Column(db.Text, nullable=True)
    treatment_plan = db.Column(db.Text, nullable=True)
    diagnosis = db.Column(db.Text, nullable=True)

    appointment = db.relationship("Appointment", back_populates="consultation")
    prescriptions = db.relationship(
        "Prescription",
        back_populates="consultation",
        cascade="all, delete-orphan",
    )
    medical_tests = db.relationship(
        "MedicalTest",
        back_populates="consultation",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_details: bool = False) -> dict:
        data = {
            "id": self.id,
            "appointment_id": self.appointment_id,
            "current_symptoms": self.current_symptoms,
            "physical_examination": self.physical_examination,
            "treatment_plan": self.treatment_plan,
            "diagnosis": self.diagnosis,
        }

        if include_details:
            data["prescriptions"] = [item.to_dict() for item in self.prescriptions]
            data["medical_tests"] = [item.to_dict() for item in self.medical_tests]

        return data
