from app.extensions import db
from app.models.user import TimestampMixin


class Doctor(db.Model, TimestampMixin):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("app_users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    full_name = db.Column(db.String(150), nullable=False)
    specialty = db.Column(db.String(120), nullable=False, index=True)
    experience_years = db.Column(db.Integer, nullable=False, default=0)
    qualification = db.Column(db.String(150), nullable=True)
    designation = db.Column(db.String(150), nullable=True)
    is_available = db.Column(db.Boolean, nullable=False, default=True, index=True)

    user = db.relationship("User", back_populates="doctor_profile")
    appointments = db.relationship(
        "Appointment",
        back_populates="doctor",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.full_name,
            "specialty": self.specialty,
            "experience_years": self.experience_years,
            "qualification": self.qualification,
            "designation": self.designation,
            "is_available": self.is_available,
        }
