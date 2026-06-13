import re
from datetime import date, datetime, time, timedelta

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_GENDERS = {"male", "female", "other", "prefer_not_to_say"}
VALID_APPOINTMENT_STATUSES = {
    "pending",
    "confirmed",
    "completed",
    "cancelled",
    "rejected",
}
VISIT_NATURES = {
    "general_checkup",
    "follow_up",
    "consultation",
    "routine_checkup",
    "emergency",
    "other",
}
APPOINTMENT_START_TIME = time(9, 0)
APPOINTMENT_END_TIME = time(17, 0)
APPOINTMENT_SLOT_MINUTES = 30


def parse_date(value):
    if not value:
        return None, None
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date(), None
    except ValueError:
        return None, "Use date format YYYY-MM-DD."


def parse_time(value):
    if not value:
        return None, None
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(str(value), fmt).time(), None
        except ValueError:
            continue
    return None, "Use time format HH:MM or HH:MM:SS."


def subtract_years(value, years):
    try:
        return value.replace(year=value.year - years)
    except ValueError:
        return value.replace(month=2, day=28, year=value.year - years)


def validate_date_of_birth(value):
    dob, error = parse_date(value)
    if error or not dob:
        return dob, error

    today = date.today()
    earliest = subtract_years(today, 100)
    if dob < earliest or dob > today:
        return dob, "Enter a valid date of birth."
    return dob, None


def generate_appointment_slots():
    slots = []
    cursor = datetime.combine(date.today(), APPOINTMENT_START_TIME)
    end = datetime.combine(date.today(), APPOINTMENT_END_TIME)
    while cursor < end:
        slots.append(cursor.time())
        cursor += timedelta(minutes=APPOINTMENT_SLOT_MINUTES)
    return slots


def validate_appointment_datetime(appointment_date, appointment_time):
    if appointment_date < date.today():
        return "Enter a valid preferred date."
    if appointment_time not in generate_appointment_slots():
        return "Enter a valid preferred time."
    return None


def normalize_email(value):
    return (value or "").strip().lower()


def validate_email(email):
    if not email:
        return "Email is required."
    if not EMAIL_PATTERN.match(email):
        return "Enter a valid email address."
    return None


def validate_password(password):
    if not password:
        return "Password is required."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    return None
