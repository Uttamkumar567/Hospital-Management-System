import pytest
import sys
from datetime import date, timedelta
from unittest.mock import Mock

from streamlit.testing.v1 import AppTest

from app import db
from app import validators as app_validators
from app.validators import validate_appointment


def test_get_connection(monkeypatch):
    fake_secrets = {
        "mysql": {
            "host": "localhost",
            "port": 3306,
            "user": "test_user",
            "password": "test_password",
            "database": "hospital_db",
        }
    }

    fake_connection = Mock()

    monkeypatch.setattr(db.st, "secrets", fake_secrets)
    monkeypatch.setattr(
        db.mysql.connector,
        "connect",
        Mock(return_value=fake_connection),
    )

    result = db.get_connection()

    assert result is fake_connection
    db.mysql.connector.connect.assert_called_once_with(
        host="localhost",
        port=3306,
        user="test_user",
        password="test_password",
        database="hospital_db",
    )


def test_appointment_with_valid_details():
    result = validate_appointment(
        date(2026, 12, 10),
        "Regular checkup",
        today=date(2026, 11, 25),
    )
    assert result is None


def test_appointment_with_past_date():
    result = validate_appointment(
        date(2026, 11, 20),
        "Regular checkup",
        today=date(2026, 11, 25),
    )
    assert result == "Appointment date cannot be in the past."


def test_appointment_with_empty_reason():
    result = validate_appointment(
        date(2026, 12, 10),
        "   ",
        today=date(2026, 11, 25),
    )
    assert result == "Please enter the reason for the appointment."


def test_appointment_uses_current_date_by_default():
    result = validate_appointment(
        date.today() + timedelta(days=1),
        "Regular checkup",
    )
    assert result is None


def test_app_loads_successfully(monkeypatch):
    # Make the app imports use the same modules as the tests.
    monkeypatch.setitem(sys.modules, "db", db)
    monkeypatch.setitem(sys.modules, "validators", app_validators)

    # Create a fake database cursor.
    fake_cursor = Mock()

    fake_cursor.fetchone.side_effect = [
        {"total": 0},
        {"total": 0},
        {"total": 0},
        {"total": 0},
    ]

    fake_cursor.fetchall.return_value = []

    # Create a fake database connection.
    fake_connection = Mock()
    fake_connection.cursor.return_value = fake_cursor

    # Replace the real database connection with the fake one.
    monkeypatch.setattr(
        db,
        "get_connection",
        Mock(return_value=fake_connection),
    )

    # Run the Streamlit application.
    at = AppTest.from_file("../app/app.py", default_timeout=20)
    at.run()

    assert not at.exception



@pytest.mark.parametrize(
    "menu",
    [
        "Dashboard",
        "Patients",
        "Doctors",
        "Appointments",
        "Medical Records",
        "Lab Tests",
        "Prescriptions",
        "Billing",
    ],
)
def test_all_pages_load_successfully(monkeypatch, menu):
    # Use the same modules as the application
    monkeypatch.setitem(sys.modules, "db", db)
    monkeypatch.setitem(sys.modules, "validators", app_validators)

    # Create fake database cursor
    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = {"total": 0}
    fake_cursor.fetchall.return_value = []

    # Create fake database connection
    fake_connection = Mock()
    fake_connection.cursor.return_value = fake_cursor

    # Mock database connection
    monkeypatch.setattr(
        db,
        "get_connection",
        Mock(return_value=fake_connection),
    )

    # Load Streamlit application
    at = AppTest.from_file("../app/app.py", default_timeout=20)

    # Select the required module
    at.run()
    at.sidebar.radio[0].set_value(menu)
    at.run()

    # Verify that the page loads without errors
    assert not at.exception, f"{menu} page failed to load"
