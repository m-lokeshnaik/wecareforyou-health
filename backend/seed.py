"""Create tables and seed a default admin account."""

from app import create_app
from app.extensions import db
from app.models import User


def seed_admin():
    app = create_app()

    with app.app_context():
        db.create_all()

        email = app.config["SEED_ADMIN_EMAIL"]
        password = app.config["SEED_ADMIN_PASSWORD"]

        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"Admin already exists: {email}")
            return

        admin = User(email=email, role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Seeded admin account: {email}")


if __name__ == "__main__":
    seed_admin()
