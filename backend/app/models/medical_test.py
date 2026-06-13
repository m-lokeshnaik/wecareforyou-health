from app.extensions import db
from app.models.user import TimestampMixin


class MedicalTest(db.Model, TimestampMixin):
    __tablename__ = "medical_tests"

    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(
        db.Integer,
        db.ForeignKey("consultations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    test_name = db.Column(db.String(200), nullable=False)
    status = db.Column(
        db.Enum(
            "recommended",
            "scheduled",
            "completed",
            "cancelled",
            name="medical_test_status",
        ),
        nullable=False,
        default="recommended",
        index=True,
    )
    notes = db.Column(db.Text, nullable=True)
    result = db.Column(db.Text, nullable=True)

    consultation = db.relationship("Consultation", back_populates="medical_tests")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "consultation_id": self.consultation_id,
            "test_name": self.test_name,
            "status": self.status,
            "notes": self.notes,
            "result": self.result,
        }
