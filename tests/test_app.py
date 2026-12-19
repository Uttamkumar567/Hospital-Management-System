import sys
from datetime import date, timedelta
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from app import db

sys.modules["db"] = db

import app.auth as app_auth
from app import validators as app_validators
from app.validators import validate_appointment


def mock_login(monkeypatch):
    monkeypatch.setitem(sys.modules, "auth", app_auth)

    monkeypatch.setattr(
        app_auth,
        "authenticate_user",
        Mock(
            return_value={
                "user_id": 1,
                "full_name": "Test Admin",
                "username": "testadmin",
                "role": "Admin",
                "is_active": 1,
            }
        ),
    )


def login_app(at):
    at.run()

    at.text_input[0].set_value("testadmin")
    at.text_input[1].set_value("testpassword")
    at.button[0].click()
    at.run()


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
    monkeypatch.setitem(sys.modules, "db", db)
    monkeypatch.setitem(sys.modules, "validators", app_validators)

    mock_login(monkeypatch)

    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = {"total": 0}
    fake_cursor.fetchall.return_value = []

    fake_connection = Mock()
    fake_connection.cursor.return_value = fake_cursor

    monkeypatch.setattr(
        db,
        "get_connection",
        Mock(return_value=fake_connection),
    )

    at = AppTest.from_file("../app/app.py", default_timeout=20)
    login_app(at)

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
    monkeypatch.setitem(sys.modules, "db", db)
    monkeypatch.setitem(sys.modules, "validators", app_validators)

    mock_login(monkeypatch)

    fake_cursor = Mock()
    fake_cursor.fetchone.return_value = {"total": 0}
    fake_cursor.fetchall.return_value = []

    fake_connection = Mock()
    fake_connection.cursor.return_value = fake_cursor

    monkeypatch.setattr(
        db,
        "get_connection",
        Mock(return_value=fake_connection),
    )

    at = AppTest.from_file("../app/app.py", default_timeout=20)
    login_app(at)

    if at.sidebar.radio:
        at.sidebar.radio[0].set_value(menu)
        at.run()

    assert not at.exception, f"{menu} page failed to load"
