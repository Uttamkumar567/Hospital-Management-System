from datetime import date


def validate_appointment(appointment_date, reason, today=None):
    if today is None:
        today = date.today()

    if appointment_date < today:
        return "Appointment date cannot be in the past."

    if not reason.strip():
        return "Please enter the reason for the appointment."

    return None
