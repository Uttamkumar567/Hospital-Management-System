
import os

import mysql.connector
import pytest


@pytest.fixture
def test_db_connection():
    password = os.getenv("TEST_DB_PASSWORD")

    if not password:
        pytest.skip("TEST_DB_PASSWORD is not configured")

    connection = mysql.connector.connect(
        host=os.getenv("TEST_DB_HOST", "localhost"),
        port=int(os.getenv("TEST_DB_PORT", "3306")),
        user=os.getenv("TEST_DB_USER", "root"),
        password=password,
        database="hospital_management_test",
    )

    yield connection

    connection.close()


def test_mysql_test_database_connection(test_db_connection):
    assert test_db_connection.is_connected()


def test_all_required_tables_exist(test_db_connection):
    cursor = test_db_connection.cursor()

    cursor.execute("SHOW TABLES")

    actual_tables = {row[0].lower() for row in cursor.fetchall()}

    expected_tables = {
        "department",
        "patient",
        "doctor",
        "appointment",
        "medical_record",
        "medicine",
        "prescription",
        "prescription_item",
        "lab_test",
        "bill",
        "bill_item",
    }

    assert expected_tables.issubset(actual_tables)

    cursor.close()
