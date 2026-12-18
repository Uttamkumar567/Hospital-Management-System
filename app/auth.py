
import hashlib
import hmac
import secrets

from db import get_connection


ROLES = ("Admin", "Doctor", "Receptionist")


def hash_password(password):
    """Create a secure PBKDF2 password hash."""
    salt = secrets.token_hex(16)
    iterations = 600_000

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    ).hex()

    return f"pbkdf2_sha256${iterations}${salt}${password_hash}"


def verify_password(password, stored_hash):
    """Verify a password against its stored hash."""
    try:
        algorithm, iterations, salt, expected_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations),
        ).hex()

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


def ensure_users_table():
    """Create the users table if it does not exist."""
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                username VARCHAR(100) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(30) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()

    finally:
        cursor.close()
        connection.close()


def create_user(full_name, username, password, role):
    """Create a new user account."""
    if role not in ROLES:
        raise ValueError("Invalid user role.")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users
                (full_name, username, password_hash, role)
            VALUES (%s, %s, %s, %s)
            """,
            (
                full_name,
                username,
                hash_password(password),
                role,
            ),
        )
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def authenticate_user(username, password):
    """Authenticate an active user."""
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, full_name, username,
                   password_hash, role, is_active
            FROM users
            WHERE username = %s
            LIMIT 1
            """,
            (username,),
        )

        user = cursor.fetchone()

        if not user or not user["is_active"]:
            return None

        if not verify_password(password, user["password_hash"]):
            return None

        user.pop("password_hash")

        return user

    finally:
        cursor.close()
        connection.close()
