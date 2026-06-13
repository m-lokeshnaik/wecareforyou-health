from app.extensions import db
from app.models.user import TimestampMixin


class Appointment(db.Model, TimestampMixin):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.Time, nullable=False)
    symptoms = db.Column(db.Text, nullable=True)
    visit_nature = db.Column(db.String(120), nullable=True)
    status = db.Column(
        db.Enum(
            "pending",
            "confirmed",
            "completed",
            "cancelled",
            "rejected",
            name="appointment_status",
        ),
        nullable=False,
        default="pending",
        index=True,
    )

    patient = db.relationship("Patient", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")
    consultation = db.relationship(
        "Consultation",
        back_populates="appointment",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def to_dict(
        self,
        include_relations: bool = False,
        include_consultation: bool = False,
    ) -> dict:
        data = {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "appointment_date": self.appointment_date.isoformat(),
            "appointment_time": self.appointment_time.strftime("%H:%M:%S"),
            "symptoms": self.symptoms,
            "visit_nature": self.visit_nature,
            "status": self.status,
        }

        if include_relations:
            if self.patient:
                data["patient_name"] = self.patient.full_name
                data["patient_mobile"] = self.patient.mobile_number
            if self.doctor:
                data["doctor_name"] = self.doctor.full_name
                data["doctor_specialty"] = self.doctor.specialty

        if include_consultation and self.consultation:
            data["consultation"] = self.consultation.to_dict(include_details=True)

        return data
