from datetime import datetime, timezone

from app.extensions import db


class Prescription(db.Model):
    __tablename__ = "prescriptions"

    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(
        db.Integer,
        db.ForeignKey("consultations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    medicine_name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(50), nullable=False, default="0-0-1")
    timing = db.Column(
        db.Enum("AF", "BF", name="prescription_timing"),
        nullable=False,
        default="AF",
    )
    duration_days = db.Column(db.Integer, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    consultation = db.relationship("Consultation", back_populates="prescriptions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "consultation_id": self.consultation_id,
            "medicine_name": self.medicine_name,
            "dosage": self.dosage,
            "timing": self.timing,
            "duration_days": self.duration_days,
            "notes": self.notes,
        }
